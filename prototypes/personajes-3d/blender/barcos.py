# Los doce barcos del juego, montados con las piezas del astillero. BARCO=id python barcos.py deja el modelo horneado y sin comprimir en la carpeta de trabajo.
import os, sys
os.environ['PERSONAJE'] = BARCO = os.environ.get('BARCO') or sys.argv[1]
from astillero import *
import velamen

# --- adornos
def lugar(p, k=1., cabeceo=0., guiñada=0.): return Matrix.Translation(p) @ Matrix.Rotation(guiñada, 4, 'Z') @ Matrix.Rotation(-cabeceo, 4, 'Y') @ Matrix.Scale(k, 4)
def figura(bolas, mat, e, grano=.011):
    """Talla descrita en su propio espacio (mira a +X). Cada tramo que no está en el eje sale también al otro lado."""
    k = e.to_scale().x; r = []
    for a, b, r0, r1 in bolas:
        for l in ((1, -1) if a[1] or b[1] else (1,)): r.append((e @ V((a[0], a[1] * l, a[2])), e @ V((b[0], b[1] * l, b[2])), r0 * k, r1 * k))
    return talla(r, mat, grano)
def ojos(e, p, r, mat):
    for l in (1, -1): bola(e @ V((p[0], p[1] * l, p[2])), r * e.to_scale().x, mat, 8)
def leon(e, mat='oro', cuerpo=True):
    b = [((0, 0, 0), (.06, 0, -.004), .062, .050), ((.07, 0, -.022), (.115, 0, -.030), .038, .030), ((.05, 0, -.062), (.095, 0, -.066), .026, .020), ((.035, .028, .030), (.075, .022, .022), .018, .014), ((-.01, .050, .058), (-.005, .055, .070), .018, .014)]
    for i in range(11):  # melena en mechones
        a = -pi / 2 + (i + .5) / 11 * 2 * pi; c, s_ = cos(a), sen(a); b += [((-.02, .001 + abs(c) * .055, s_ * .062), (-.075, .002 + abs(c) * .105, s_ * .115 - .012), .030, .013)] if c > -.05 else []
    b += [((-.05, 0, .05), (-.12, 0, .06), .05, .035), ((-.05, 0, -.06), (-.10, 0, -.13), .055, .045)]
    if cuerpo: b += [((-.08, 0, -.08), (-.17, 0, -.22), .068, .050), ((-.05, .050, -.12), (.055, .062, -.13), .026, .020), ((.055, .062, -.13), (.085, .062, -.10), .024, .022), ((-.17, .040, -.22), (-.10, .062, -.27), .032, .024)]
    figura(b, mat, e); ojos(e, (.078, .030, .008), .008, 'negro')
def craneo(e, mat='craneo'):
    figura([((-.02, 0, .03), (.02, 0, .035), .082, .076), ((.045, 0, -.030), (.062, 0, -.055), .044, .036), ((.035, .042, -.012), (.052, .034, -.022), .022, .018), ((.02, .034, -.085), (.066, .016, -.105), .018, .018), ((-.01, .046, -.05), (.02, .036, -.088), .016, .016)], mat, e)
    for l in (1, -1): bola(e @ V((.074, .031 * l, .020)), .025 * e.to_scale().x, 'oscuro', 10)
    bola(e @ V((.096, 0, -.022)), .012 * e.to_scale().x, 'oscuro', 8)
    for i in range(5): bola(e @ V((.092, (i - 2) * .013, -.072)), .008 * e.to_scale().x, 'blanco', 6)
def dragon(e, mat='l_dorada', ojo='vidrio', fiero=1.):
    figura([((-.10, 0, .0), (0, 0, .018), .060, .056), ((0, 0, .018), (.13, 0, .004), .050, .034), ((.13, 0, .004), (.17, 0, .022), .034, .022), ((-.03, 0, -.045), (.10, 0, -.085), .036, .019), ((.10, 0, -.085), (.125, 0, -.070), .018, .012), ((.0, .036, .055), (.05, .030, .052), .018, .013),
            ((-.05, .034, .05), (-.15, .052, .105), .021, .012), ((-.15, .052, .105), (-.21, .046, .15), .013, .006), ((-.09, .050, .0), (-.17, .085, -.005), .020, .008), ((-.08, .046, -.045), (-.15, .072, -.075), .018, .007), ((-.12, 0, .055), (-.17, 0, .095), .022, .008), ((.155, .018, .026), (.150, .026, .046), .012, .007)], mat, e)
    for i in range(5):
        for l in (1, -1): x = .05 + .022 * i; torno('diente', [(.0075, 0), (0, -.030 * fiero)], 5, 'blanco', e @ Matrix.Translation((x, l * (.026 - .003 * i), -.018))); torno('diente', [(.0065, 0), (0, .024 * fiero)], 5, 'blanco', e @ Matrix.Translation((x - .012, l * .015, -.075)))
    ojos(e, (.030, .044, .034), .012, ojo)
def jabali(e, mat='oro'):
    figura([((-.10, 0, .0), (.0, 0, .0), .085, .070), ((.0, 0, -.005), (.13, 0, -.03), .062, .036), ((.13, 0, -.03), (.15, 0, -.028), .038, .038), ((.0, 0, -.065), (.09, 0, -.082), .030, .020), ((-.02, .050, .055), (-.055, .080, .115), .024, .010), *[((-.05 - .04 * i, 0, .075), (-.09 - .04 * i, 0, .135 - .01 * i), .022, .008) for i in range(4)]], mat, e)
    ojos(e, (.048, .046, .022), .010, 'negro')
    for l in (1, -1): tubo('colmillo', [e @ V(p) for p in curva([(.095, .032 * l, -.06), (.120, .056 * l, -.045), (.118, .062 * l, .005)], 8)], .01, 'blanco', False, 6, [.010 * (1 - i / 10) * e.to_scale().x for i in range(9)])
def cierva(e, mat='oro'):
    figura([((-.14, 0, -.10), (.0, 0, -.02), .052, .058), ((.0, 0, -.01), (.05, 0, .11), .040, .026), ((.05, 0, .125), (.115, 0, .105), .028, .015), ((.0, .034, -.05), (.10, .034, -.035), .018, .012), ((.10, .034, -.035), (.085, .034, -.085), .012, .010), ((-.14, .036, -.12), (-.10, .040, -.20), .026, .013), ((-.10, .040, -.20), (-.16, .040, -.27), .013, .010), ((.035, .018, .145), (.010, .040, .185), .012, .006), ((-.18, 0, -.08), (-.21, 0, -.05), .016, .008)], mat, e, .009)
def ala(p, l, k, mat='oro', plumas=8, tono=None):
    """Ala abierta hacia atrás, pluma a pluma."""
    for i in range(plumas):
        t = i / (plumas - 1); a = mezcla(1.35, .10, t); L = k * mezcla(1., .55, t); d = V((-cos(a), .28 * l, sen(a))); o = V(p) + V((-.05 * k * i / plumas * 3, .012 * l, -.02 * k * i)); m = V((sen(a), 0, cos(a)))
        rejilla('pluma', lambda u, v: o + d * L * v + m * (u - .5) * k * .20 * sen(pi * min(1, .25 + v * .72)) + V((0, .012 * l * sen(pi * u), 0)), 4, 8, tono if tono and i % 2 else mat)
def grifo(e, mat='oro'):
    figura([((-.04, 0, -.12), (.0, 0, .0), .060, .048), ((.0, 0, .0), (.02, 0, .10), .046, .042), ((.045, 0, .10), (.090, 0, .085), .030, .018), ((.090, 0, .085), (.098, 0, .058), .016, .006), ((.0, .024, .135), (-.02, .036, .180), .014, .005), ((-.01, .040, -.06), (.08, .045, -.02), .022, .014), ((.08, .045, -.02), (.10, .045, -.06), .016, .012), ((-.05, .040, -.15), (.02, .045, -.20), .030, .018)], mat, e)
    ojos(e, (.045, .036, .115), .007, 'negro')
    for l in (1, -1): ala(e @ V((-.03, .045 * l, .02)), l, .30 * e.to_scale().x, mat)
def voluta(p, r, giro=1, vueltas=1.6, grueso=.040, mat='l_roble', ancho=1., ini=0.):
    """Remate en caracol, en el plano de crujía. Sigue desde p con la tangente hacia arriba (ini la inclina)."""
    n = int(26 * vueltas); c = V(p) + V((-giro * r * cos(ini), 0, r * sen(ini) * -1)); q = []
    for i in range(n + 1): t = i / n; a = t * vueltas * 2 * pi - ini; R = r * (1 - t * .86); q.append(c + V((giro * R * cos(a), 0, R * sen(a))))
    tubo('voluta', q, grueso, mat, False, 8, [grueso * (1 - .62 * i / n) for i in range(n + 1)]); bola(c, grueso * .75, mat, 8); return c
def loto(p, eje, k, capas=3):
    e = Matrix.LocRotScale(p, V((0, 0, 1)).rotation_difference(V(eje).normalized()), V((k, k, k))); torno('caliz', [(.03, -.10), (.10, -.02), (.16, .04), (.02, .05)], 12, 'oro', e)
    for c in range(capas):
        for i in range(7):
            a = 2 * pi * (i + c * .5) / 7; R = e @ Matrix.Rotation(a, 4, 'Z'); ab = mezcla(.30, .13, c / 2); h = mezcla(.42, .55, c / 2)
            rejilla('petalo', lambda u, v: R @ V((.09 + ab * v ** 1.4 - .03 * sen(pi * u), (u - .5) * .22 * sen(pi * min(1, v * .80 + .22)) ** .8, h * v)), 4, 7, ('turquesa', 'blanco', 'oro')[(c + i) % 3])
def ancla(casco, s=.90, d=.16):
    for l in (1, -1):
        q, n = casco.en(s, casco.borda(s) - d, l, .020); columna(q + V((0, 0, .07)), q - V((0, 0, .08)), .009, 'hierro', None, 6); tubo('uña', [q + V((x, 0, -.08 + abs(x) * .75)) for x in (-.055, -.03, 0, .03, .055)], .009, 'hierro', False, 6); columna(q + V((-.045, 0, .06)), q + V((.045, 0, .06)), .010, 'l_oscura', None, 6)
def barandilla(casco, s0, s1, alto=.055, mat='l_roble', n=14, sube=0.):
    for l in (1, -1):
        ss = [mezcla(s0, s1, i / n) for i in range(n + 1)]; ps = [casco.p(s, 1, l) + V((0, -.012 * l, sube)) for s in ss]
        for p in ps: columna(p, p + V((0, 0, alto)), .007, mat, None, 5)
        tubo('pasamanos', [p + V((0, 0, alto)) for p in ps], .010, mat, False, 6)
def ventanal(casco, filas, luz='vidrio', marco='oro', fanales=3, corona=True, ancho=.80):
    """Popa de navío: galerías de ventanas, jardines a los lados, coronamiento y fanales."""
    x = -casco.L / 2
    for z, n in filas:
        w = casco.p(0, casco.v_de(0, z)).y * 2 * ancho; xz = casco.p(0, casco.v_de(0, z)).x - .006
        for i in range(n): y = (i - (n - 1) / 2) * w / n; caja('ventana', (xz, y, z), (.014, w / n * .66, .072), luz); caja('parteluz', (xz - .006, y, z), (.010, .008, .078), marco); caja('parteluz', (xz - .006, y, z), (.010, w / n * .68, .007), marco)
        for h in (-.052, .052): caja('cornisa', (xz - .010, 0, z + h), (.040, w * 1.10, .016), marco)
        for l in (1, -1):
            for i in range(3):
                q, m = casco.en(.030 + .038 * i, z, l, .010); caja('jardin', q, (.080, .050, .118), 'l_oscura'); caja('ventana', q + V((0, .024 * l, 0)), (.050, .012, .066), luz)
            for h in (-.060, .060): q0, q1 = casco.en(.008, z + h, l, .040)[0], casco.en(.135, z + h, l, .034)[0]; columna(q0, q1, .012, marco, None, 6)
            q = casco.en(.068, z, l, .012)[0]
    zt = casco.borda(0); w = casco.p(0, 1).y
    if corona:
        malla('coronamiento', lambda u, v: V((x - .012 - .01 * sen(pi * u), (u - .5) * w * 2.06, zt - .03 + v * (.05 + .085 * sen(pi * u) ** 2))), 20, 4, marco); torno('medallon', [(0, .03), (.04, .024), (.055, .006), (.055, 0)], 14, marco, Matrix.LocRotScale(V((x - .025, 0, zt + .028)), V((0, 0, 1)).rotation_difference(V((-1, 0, 0))), None))
    for i in range(fanales): y = (i - (fanales - 1) / 2) * w * .85; columna(V((x - .01, y, zt)), V((x - .05, y, zt + .16)), .008, 'hierro', None, 5); farol((x - .05, y, zt + .21), .040, luz)
def baupres(casco, hasta=(.62, .46), r=.034, mat='l_roble', cruz=True):
    a = V((casco.L / 2 - .34, 0, casco.borda(.92) - .04)); b = V((casco.L / 2 + hasta[0], 0, casco.borda(1) + hasta[1])); columna(a, b, r, mat, r * .5, 8)
    for t in (.45, .72): q = a.lerp(b, t); torno('zuncho', [(r * .8, -.012), (r * 1.1, -.008), (r * 1.1, .008), (r * .8, .012)], 8, 'hierro', Matrix.LocRotScale(q, V((0, 0, 1)).rotation_difference((b - a).normalized()), None))
    return b
def espolon_(casco, punta, mat='l_oscura', filo='oro'):
    """Tajamar de navío: la pieza curva que sale de la roda y lleva la figura."""
    x = casco.L / 2; z = casco.borda(1); p = V(punta)
    for l in (1, -1):
        for h, g in ((-.02, .013), (-.10, .013), (-.19, .016)): a = casco.en(.955, z + h - .02, l, .008)[0]; tubo('brazal', curva([a, V((x + .02, .055 * l, z + h - .035)), p + V((-.06, .012 * l, -.05 + h * .35))], 12), g, filo, False, 6)
    malla('tajamar', lambda u, v: V((mezcla(x - .03 - .16 * (1 - v), p.x - .03, u ** .9 * mezcla(.35, 1, v)), 0, mezcla(z - .42, z - .06, v) + (p.z - z) * u ** 2 * v)), 10, 6, mat.replace('l_', '')); grosor(piezas[-1], .035)
def estays(puntos):
    for a, b in puntos: cuerda(a, b, .0055)
def gente(casco, z, s0, s1, n, ropas, gorro=None):
    tripulacion(casco, [(random.uniform(s0, s1), random.uniform(-.62, .62), z(s0) if callable(z) else z) for _ in range(n)], ropas, gorro)

# --- navíos de vela
def navio(mat, filas, castillos=(.15, .13, .10), franjas=(), L=3.3, B=.84, base=.46, color_costado=None, marco='oro', luz='vidrio', tapa='rojo', fig=None, velas_=None, fanales=3, barriga=.20, cofas=True, alto=1., ropas=('rojo', 'blanco', 'azul'), gorro='negro', madera_palo='l_roble'):
    BANDAS.extend(franjas); arrufo = lambda s: base + .16 * abs(2 * s - .95) ** 2.4; c1, c2, c3 = castillos
    borda = lambda s: arrufo(s) + c1 * paso(.365, .350, s) + c2 * paso(.190, .175, s) + c3 * paso(.765, .780, s)
    k = Casco(L=L, B=B, T=.24, borda=borda, base=arrufo, proa=.34, popa=.16, lleno=2.8, fino=.72, popa_ancha=.70, cuerpo=.50, barriga=barriga, mat=mat, forma=.42)
    zc = arrufo(.55) - .10; za = borda(.27) - .085; zp = borda(.09) - .07; zf = borda(.88) - .085
    k.cubierta(.35, .78, 0, z=zc); k.cubierta(.175, .355, 0, z=za); k.cubierta(.004, .18, 0, z=zp); k.cubierta(.770, .985, 0, z=zf)
    k.mamparo(.352, zc, za, mat); k.mamparo(.178, za, zp, mat); k.mamparo(.772, zc, zf, mat, 1)
    for d in (-.004, .105, .235, .335): k.moldura(d, .013, 'l_oscura' if d else marco)
    for a, b in ((.0, .177), (.180, .352), (.352, .768), (.778, .985)):  # regala de cada tramo
        for l in (1, -1): tubo('regala', [k.p(mezcla(a, b, i / 12), 1, l) + V((0, 0, .006)) for i in range(13)], .014, marco if color_costado else 'l_oscura', False, 6)
    for z, s0, s1, n in filas:
        for i in range(n): s = mezcla(s0, s1, i / (n - 1)); k.cañon(s, arrufo(s) - z, tapa)
    caja('escotilla', (.12, 0, zc + .02), (.30, .22, .035), 'l_oscura'); caja('bote', (.40, 0, zc + .05), (.34, .15, .07), 'l_clara')
    ventanal(k, [(zp - .10, 5), (zp - .235, 4)], luz, marco, fanales); ancla(k)
    x = L / 2; punta = V((x + .20, 0, k.borda(1) + .02)); espolon_(k, punta, 'l_oscura', marco); fig(punta); pb = baupres(k, mat=madera_palo)
    m1, m2, m3 = (.98, 0, 0), (.06, 0, 0), (-.92, 0, 0); H = [2.55 * alto, 2.95 * alto, 2.25 * alto]
    for xm, h, z0 in ((m1[0], H[0], zf - .1), (m2[0], H[1], zc - .1), (m3[0], H[2], za - .1)): palo(xm, z0, h, .036 if xm < .9 else .032, madera_palo, (h * .52,) if cofas else (), marco); obenques(k, xm, h * .53, .30, 4, 6)
    estays([(pb, (m1[0], 0, H[0] - .1)), (pb.lerp(V((x, 0, .8)), .4), (m1[0], 0, H[0] * .54)), ((m1[0], 0, H[0] * .55), (m2[0], 0, H[1] * .75)), ((m2[0], 0, H[1] * .55), (m3[0], 0, H[2] * .85)), ((m1[0], 0, H[0]), (m2[0], 0, H[1] - .1)), ((-x, .2, k.borda(0)), (m3[0], 0, H[2] - .1)), ((-x, -.2, k.borda(0)), (m3[0], 0, H[2] - .1))])
    velas_(k, pb, m1[0], m2[0], m3[0], H); DATOS['proa'] = [round(punta.x + .1, 3), round(punta.z, 3), 0]
    gente(k, zc, .42, .74, 7, ropas, gorro); gente(k, za, .20, .33, 4, ropas, gorro); gente(k, zp, .05, .15, 2, ropas, gorro); gente(k, zf, .82, .92, 2, ropas, gorro); return k
def trapo(k, pb, a, b, c, H, foque='lisa', grande='mayor', chica='lisa', cruda='menor'):
    """Aparejo de navío: mayor y gavia en cada palo, y un foque."""
    h = H[0]; cuadra(a, h * .53, h * .33, 1.06, 1.18, chica, .22, sube=.08); cuadra(a, h * .86, h * .57, .78, 1.02, cruda, .20, sube=.09)
    h = H[1]; cuadra(b, h * .53, h * .30, 1.24, 1.38, grande, .26, sube=.09); cuadra(b, h * .87, h * .57, .90, 1.18, cruda, .23, sube=.10)
    h = H[2]; cuadra(c, h * .86, h * .57, .66, .88, cruda, .17, sube=.08); cuadra(c, h * .53, h * .38, .84, .94, chica, .16, sube=.06)
    p = V((a, 0, H[0] * .84)); q = V((a + .06, 0, H[0] * .36)); triangulo(p, pb - V((.04, 0, .02)), q, foque)
def galicia():
    def fig(p): leon(lugar(p + V((.02, 0, .06)), 1.35, .15), 'oro')
    def v(k, pb, a, b, c, H): trapo(k, pb, a, b, c, H); bandera((b, 0, H[1] - .02), .62, .36); gallardete((a, 0, H[0]), .36); gallardete((c, 0, H[2]), .32)
    navio('oscura', [(.185, .20, .86, 9), (.330, .17, .86, 9)], franjas=[(.115, .245, 'amarillo'), (.275, .385, 'amarillo'), (-.30, -.02, 'amarillo')], fig=fig, velas_=v, ropas=('blanco', 'azul', 'rojo'), base=.52, color_costado=1)
def venganza():
    def fig(p): craneo(lugar(p + V((.03, 0, .07)), 1.55, -.05)); [tubo('hueso', [p + V((-.05, -.17 * l, -.10)), p + V((-.02, .17 * l, .0 - .02))], .016, 'craneo', False, 6) for l in (1, -1)]
    def v(k, pb, a, b, c, H): trapo(k, pb, a, b, c, H, 'menor'); bandera((b, 0, H[1] - .02), .72, .42); gallardete((a, 0, H[0]), .30)
    navio('oscura', [(.180, .20, .86, 9)], franjas=[(.115, .245, 'rojo'), (-.30, -.02, 'negro')], fig=fig, velas_=v, tapa='negro', luz='vidrio', marco='bronce', ropas=('negro', 'rojo', 'l_oscura'), gorro='rojo', madera_palo='l_oscura', castillos=(.14, .14, .11))
def shtandart():
    def fig(p): leon(lugar(p + V((.02, 0, .06)), 1.35, .15), 'oro'); torno('corona', [(.035, 0), (.05, .055), (.03, .035), (0, .06)], 8, 'oro', lugar(p + V((-.03, 0, .165))))
    def v(k, pb, a, b, c, H): trapo(k, pb, a, b, c, H); bandera((b, 0, H[1] - .02), .72, .44); gallardete((a, 0, H[0]), .34); gallardete((c, 0, H[2]), .32)
    navio('oscura', [(.175, .18, .86, 10)], franjas=[(.105, .245, 'amarillo'), (.300, .345, 'amarillo'), (-.30, -.10, 'verde')], fig=fig, velas_=v, ropas=('verde', 'blanco', 'verde'), castillos=(.11, .09, .07), B=.78)
def goldenhind():
    DIBUJO['zigzag'] = (.030, .115, .105, ('rojo', 'amarillo', 'blanco'))
    def fig(p): cierva(lugar(p + V((.04, 0, .15)), 1.35, .35), 'oro')
    def v(k, pb, a, b, c, H):
        h = H[0]; cuadra(a, h * .74, h * .36, .84, 1.00, 'menor', .24, sube=.10); h = H[1]; cuadra(b, h * .68, h * .30, 1.16, 1.32, 'mayor', .30, sube=.12); cuadra(b, h * .90, h * .72, .56, .84, 'lisa', .13, sube=.05)
        h = H[2]; cuadra(c, h * .80, h * .44, .66, .84, 'menor', .18, sube=.08); [bandera((x, 0, z - .02), w, w * .62) for x, z, w in ((b, H[1], .52), (a, H[0], .32), (c, H[2], .32))]
    k = navio('clara', [(.200, .24, .84, 7)], franjas=[(-.40, -.02, 'rojo')], fig=fig, velas_=v, castillos=(.19, .19, .15), L=3.15, B=.86, ropas=('rojo', 'verde', 'l_oscura'), barriga=.26, luz='vidrio')
    for l in (1, -1):  # rombos dorados del alcázar
        for i in range(6): q, n = k.en(.03 + .026 * i * 1.0 + .16 * (i > 5), k.borda(.1) - .055, l, .008); torno('rombo', [(0, .010), (.030, 0)], 4, 'oro', Matrix.LocRotScale(q, V((0, 0, 1)).rotation_difference(n), None))
def juncorojo():
    BANDAS.extend([(.0, .085, 'negro'), (.10, .125, 'amarillo')]); base = lambda s: .46 + .30 * abs(2 * s - 1) ** 2.2; borda = lambda s: base(s) + .16 * paso(.27, .255, s)
    k = Casco(L=3.2, B=.94, T=.24, borda=borda, base=base, proa=.50, popa=.14, lleno=2.6, fino=.62, popa_ancha=.78, cuerpo=.48, barriga=.10, mat='roja', forma=.45); zc = .40; zp = borda(.12) - .10
    k.cubierta(.26, .97, 0, z=zc); k.cubierta(.004, .265, 0, z=zp); k.mamparo(.262, zc, zp, 'roja')
    for d in (0, .10, .22): k.moldura(d, .016 if not d else .011, 'oro' if d == .10 else 'l_roja')
    for z in range(5): s = .30 + .10 * z; k.cañon(s, base(s) - .185, 'negro')
    k.ojo(.90, .44, .092, 'negro'); barandilla(k, .02, .25, .07, 'l_roja', 9)
    # pabellón de popa, con sus tejados curvos
    for z0, w, h, l in ((zp, .60, .22, .52), (zp + .28, .42, .17, .34)):
        xc = -1.26; caja('pabellon', (xc, 0, z0 + h / 2), (l, w, h), 'l_roja')
        for i in range(4):
            for s_ in (1, -1): caja('celosia', (xc + (i - 1.5) * l / 4.4, s_ * w / 2, z0 + h * .55), (l / 6.5, .014, h * .5), 'vidrio'); columna(V((xc + (i - 1.5) * l / 3.05, s_ * (w / 2 + .01), z0)), V((xc + (i - 1.5) * l / 3.05, s_ * (w / 2 + .01), z0 + h)), .010, 'oro', None, 6)
        caja('celosia', (xc + l / 2, 0, z0 + h * .5), (.014, w * .5, h * .6), 'vidrio')
        rejilla('tejado', lambda u, v: V((xc + (u - .5) * (l + .24), (v - .5) * (w + .24), z0 + h + .10 * (1 - abs(2 * v - 1)) ** 1.0 * 1.0 + .055 * (abs(2 * v - 1) ** 5 + abs(2 * u - 1) ** 6))), 14, 14, 'negro'); grosor(piezas[-1], .02)
        columna(V((xc - l / 2 - .06, 0, z0 + h + .125)), V((xc + l / 2 + .06, 0, z0 + h + .125)), .016, 'oro', None, 6)
        for a in (1, -1):
            for b in (1, -1): farol((xc + a * (l / 2 + .10), b * (w / 2 + .10), z0 + h - .03), .032)
    x = k.L / 2; dragon(lugar((x + .06, 0, borda(1) - .03), 1.75, .05), 'oro', 'fuego', 1.2); pb = V((x + .34, 0, borda(1) + .40)); columna(V((x - .40, 0, .55)), pb, .034, 'l_oscura', .018, 8); ancla(k, .84, .20)
    H = [2.10, 2.90, 1.98]; mm = [1.02, .06, -.86]
    for xm, h, r in zip(mm, H, (.034, .042, .032)): palo(xm, zc - .1, h, r, 'l_oscura', (), 'oro'); farol((xm, 0, h + .06), .046)
    junco(mm[0], H[0] - .08, .98, .82, 'menor', 6); junco(mm[1], H[1] - .10, .84, 1.36, 'mayor', 8); junco(mm[2], H[2] - .06, 1.24, .74, 'menor', 5)
    gallardete((mm[1], 0, H[1] + .12), .80, .17); gallardete((mm[0], 0, H[0] + .12), .40, .10); gallardete((mm[2], 0, H[2] + .12), .44, .10); estays([(pb, (mm[0], 0, H[0])), ((mm[0], 0, H[0]), (mm[1], 0, H[1])), ((mm[1], 0, H[1]), (mm[2], 0, H[2]))])
    for xm, h in zip(mm, H): obenques(k, xm, h * .9, .20, 3, 0)
    for l in (1, -1):
        for s in (.36, .48, .60, .72): q = k.p(s, 1, l); columna(q, q + V((0, .02 * l, .16)), .008, 'l_oscura', None, 5); farol(q + V((0, .045 * l, .13)), .030)
    k.remos(.34, .80, 9, .30, 1, .80); DATOS['proa'] = [x + .30, borda(1) - .05, 0]; gente(k, zc, .32, .85, 9, ('rojo', 'l_oscura', 'negro'), 'l_clara'); gente(k, zp, .20, .24, 1, ('oro',))

# --- barcos de remos
def galera(mat, L=3.5, B=.66, base=.34, sube=.26, popa_sube=None, potencia=3., franjas=(), filas=1, remos=14, largo=.95, baja=.09, proa=.22, popa=.24, forma=.55, cubierta=.10, T=.17, regala='l_oscura', rema=(.20, .84), molduras=(0, .10), lleno=2.2, fino=.80, barriga=.04, popa_ancha=.0, pasarela=True):
    BANDAS.extend(franjas); ps = sube if popa_sube is None else popa_sube; borda = lambda s: base + (sube if s > .5 else ps) * abs(2 * s - 1) ** potencia
    k = Casco(L=L, B=B, T=T, borda=borda, base=borda, proa=proa, popa=popa, lleno=lleno, fino=fino, popa_ancha=popa_ancha, cuerpo=.5, barriga=barriga, mat=mat, forma=forma, quilla=.09); z = base - cubierta
    k.cubierta(.06, .94, 0, z=z); k.zc = z
    for d in molduras: k.moldura(d, .015 if not d else .010, regala)
    for i in range(12): s = mezcla(.18, .82, i / 11); q = k.p(s, k.v_de(s, z + .05)); caja('banco', (q.x, 0, z + .05), (.05, q.y * 1.9, .018), 'l_roble')
    if pasarela: caja('crujia', (0, 0, z + .065), (L * .62, .14, .02), 'l_clara')
    k.remos(rema[0], rema[1], remos, baja, filas, largo); return k
def aparejo(k, x, h, w, region='mayor', z0=.72, sep=.05, mat='l_roble', panza=.30, sube=.15, verga=.90, est=True, w0=1.06):
    w *= 1.12; palo(x, k.zc - .05, h, .036, mat, (), 'oro'); cuadra(x, h * verga, z0, w, w * w0, region, panza, .020, sube, sep); obenques(k, x, h * .90, .26, 4, 0)
    if est: cuerda((x, 0, h * .94), k.p(.97, 1, 0) + V((0, 0, 0)), .006); cuerda((x, 0, h * .94), k.p(.04, 1, 0), .006)
    q = [k.p(k.s_de(x + d), 1, l) for l in (1, -1) for d in (-.35, .25)]
    for l, p in zip((1, 1, -1, -1), q): cuerda((x + .08, l * w * .52, z0 + .02), p, .0045)
def trirreme():
    k = galera('oscura', L=3.7, B=.62, base=.42, sube=.22, popa_sube=.30, filas=3, remos=15, largo=1.0, baja=.115, franjas=[(.02, .075, 'morado'), (.085, .10, 'amarillo')], molduras=(0, .085, .285), regala='oro', rema=(.19, .83), fino=.70)
    x = k.L / 2; z = k.borda(1); k.ojo(.905, .36, .070, 'azul'); k.escudos(.20, .80, 15, [('oro', 'bronce'), ('bronce', 'oro')], .058)
    # espolón de bronce, a flor de agua
    figura([((-.34, 0, .02), (.08, 0, -.02), .075, .062), ((.08, 0, -.02), (.36, 0, .005), .055, .022), ((.0, 0, .035), (.30, 0, .040), .030, .012), ((-.30, .03, .06), (.0, .02, .03), .040, .024)], 'bronce', lugar((x + .02, 0, .02), 1.15), .013)
    tubo('roda', curva([(x - .04, 0, z - .06), (x + .06, 0, z + .13), (x + .0, 0, z + .26)], 12), .045, 'l_oscura', False, 8, [.05 - .0015 * i for i in range(13)]); grifo(lugar((x + .05, 0, z + .34), 1.30), 'oro')
    p = curva([(-x + .02, 0, k.borda(0) - .05), (-x - .13, 0, k.borda(0) + .20), (-x - .10, 0, k.borda(0) + .48)], 16); tubo('codaste', p, .04, 'l_oscura', False, 8, [.050 - .0014 * i for i in range(17)]); voluta(p[-1], .115, -1, 1.5, .030, 'oro')
    aparejo(k, .10, 2.45, 1.55, z0=.86); gallardete((.10, 0, 2.47), .44, .11); columna(V((-x + .28, 0, .5)), V((-x + .24, 0, 1.25)), .012, 'l_roble'); gallardete((-x + .24, 0, 1.24), .26, .08)
    for i in range(5):  # toldilla del trierarca
        xx = -1.42 + .11 * i; tubo('arco', [V((xx, .20 * cos(a), .52 + .24 * sen(a))) for a in [pi * j / 10 for j in range(11)]], .008, 'oro', False, 5)
    rejilla('toldo', lambda u, v: V((mezcla(-1.44, -.96, u), .205 * cos(pi * v), .52 + .245 * sen(pi * v))), 8, 12, 'morado'); DATOS['proa'] = [x + .42, .03, 0]; gente(k, k.zc + .075, .30, .82, 10, ('morado', 'bronce', 'blanco'), 'bronce')
def clewbay():
    k = galera('oscura', L=3.2, B=.80, base=.42, sube=.30, popa_sube=.24, remos=10, largo=.98, baja=.17, molduras=(0, .10, .20), T=.20, rema=(.20, .80), popa_ancha=.35, lleno=2.6, barriga=.08)
    x = k.L / 2; z = k.borda(1); jabali(lugar((x + .06, 0, z - .06), 1.75, -.05), 'oro'); q = curva([(x - .10, 0, z - .02), (x - .02, 0, z + .24), (x + .08, 0, z + .42)], 12); tubo('roda', q, .05, 'l_oscura', False, 8, [.052 - .002 * i for i in range(13)]); gallardete(q[-1], .24, .09)
    p = curva([(-x + .08, 0, k.borda(0) - .05), (-x - .04, 0, k.borda(0) + .16), (-x + .0, 0, k.borda(0) + .30)], 12); tubo('codaste', p, .04, 'l_oscura', False, 8); voluta(p[-1], .07, -1, 1.4, .026, 'l_oscura')
    k.escudos(.15, .82, 13, [('verde', 'blanco'), ('blanco', 'verde')], .078, .02); barandilla(k, .03, .13, .08); barandilla(k, .87, .95, .08, n=5)
    for l in (1, -1):  # garfios de abordaje colgados
        for s in (.86, .80):
            a, n = k.en(s, k.borda(s), l, .02); b = a - V((0, -.02 * l, .24)); cuerda(a, b, .007)
            for g in range(3): an = 2 * pi * g / 3; tubo('garfio', curva([b, b + V((.03 * cos(an), .03 * sen(an), -.045)), b + V((.055 * cos(an), .055 * sen(an), -.005))], 6), .007, 'hierro', False, 5)
    aparejo(k, .02, 2.45, 1.50, z0=.84); bandera((.02, 0, 2.44), .46, .22, cae=.10); DATOS['proa'] = [x + .28, z - .1, 0]; gente(k, k.zc + .075, .18, .84, 11, ('verde', 'l_roble', 'l_oscura'))
def drakkar():
    k = galera('roble', L=3.3, B=.74, base=.33, sube=.42, popa_sube=.42, potencia=3.4, remos=11, largo=1.0, baja=.10, molduras=(0, .09, .17, .25), forma=.70, regala='l_roble', rema=(.22, .80))
    x = k.L / 2; z = k.borda(1); q = curva([(x - .10, 0, z - .16), (x + .10, 0, z + .20), (x + .03, 0, z + .52), (x + .09, 0, z + .74)], 22); tubo('cuello', q, .06, 'l_dorada', False, 10, [.070 - .0010 * i for i in range(23)]); dragon(lugar((x + .15, 0, z + .77), 1.75, .10), 'l_dorada', 'vidrio')
    for i in range(12):  # crines del cuello
        a = q[4 + i]; torno('cresta', [(.026, 0), (0, .085)], 5, 'oro', Matrix.LocRotScale(a + V((-.05, 0, .01)), V((0, 0, 1)).rotation_difference(V((-1, 0, .5))), None))
        for l in (1, -1): bola(a + V((.0, .058 * l, 0)), .015, 'oro', 6)
    p = curva([(-x + .10, 0, z - .16), (-x - .08, 0, z + .16), (-x - .04, 0, z + .44)], 16); tubo('codaste', p, .05, 'l_dorada', False, 10, [.060 - .0014 * i for i in range(17)]); voluta(p[-1], .12, -1, 1.7, .036, 'l_dorada')
    k.escudos(.19, .82, 13, [('rojo', 'blanco'), ('azul', 'amarillo'), ('negro', 'blanco'), ('amarillo', 'rojo'), ('blanco', 'azul')], .088, .015, 'hierro'); aparejo(k, .02, 2.45, 1.55, z0=.78, panza=.28); gallardete((.02, 0, 2.47), .55, .13)
    DATOS['proa'] = [x + .10, .25, 0]; gente(k, k.zc + .075, .20, .82, 12, ('l_oscura', 'l_roble', 'rojo'), 'hierro')
def naglfar():
    k = galera('hueso', L=3.4, B=.76, base=.36, sube=.46, popa_sube=.26, potencia=3.2, remos=11, largo=1.0, baja=.10, molduras=(0,), regala='craneo', rema=(.20, .78))
    x = k.L / 2; z = k.borda(1); q = curva([(x - .14, 0, z - .22), (x + .08, 0, z + .14), (x + .0, 0, z + .48), (x + .08, 0, z + .74)], 24); tubo('cuello', q, .06, 'craneo', False, 9, [.080 - .0013 * i for i in range(25)]); dragon(lugar((x + .15, 0, z + .77), 2.05, .06), 'craneo', 'fuego', 1.7)
    for i in range(3, 24, 2):  # vértebras
        a = q[i]; torno('vertebra', [(.02, -.02), (.088 - .0015 * i, 0), (.02, .02)], 9, 'craneo', Matrix.LocRotScale(a, V((0, 0, 1)).rotation_difference((q[min(24, i + 1)] - q[i - 1]).normalized()), None)); torno('espina', [(.022, 0), (0, .13)], 5, 'craneo', Matrix.LocRotScale(a + V((-.05, 0, 0)), V((0, 0, 1)).rotation_difference(V((-1, 0, .6))), None))
    for l in (1, -1):  # costillas y uñas de muerto que cubren la proa
        for i in range(13): s = .10 + .067 * i; tubo('costilla', [k.en(s + .03 * (j / 8) ** 2, mezcla(-.10, k.borda(s) + .07, j / 8), l, .016 if j < 8 else .0)[0] for j in range(9)], .02, 'craneo', False, 6, [.012 + .010 * sen(pi * j / 8) for j in range(9)])
        for f in range(5):
            for i in range(6):
                s = .985 - .032 * i - .012 * (f % 2); h = .02 + .13 * f
                if h < k.borda(s) - .06: a, n = k.en(s, h, l, .010); b = k.en(s - .05, h + .10, l, .034)[0]; t = (b - a).normalized(); w = n.cross(t); rejilla('uña', lambda u, v: a + (b - a) * v * 1.35 + w * (u - .5) * .085 * (1 - v ** 3) + n * .022 * sen(pi * u) * (1 - v * .5), 4, 5, 'craneo')
    p = curva([(-x + .10, 0, k.borda(0) - .10), (-x - .10, 0, k.borda(0) + .18), (-x - .02, 0, k.borda(0) + .42)], 14); tubo('codaste', p, .05, 'craneo', False, 8, [.055 - .003 * i for i in range(15)])
    k.escudos(.26, .76, 9, [('craneo', 'hierro')], .070, .03, 'hierro')
    for xm, h, w, rg in ((.95, 2.0, .92, 'menor'), (.02, 2.45, 1.40, 'mayor'), (-.86, 1.90, .86, 'lisa')): palo(xm, k.zc - .05, h, .032, 'l_oscura', (), 'craneo'); cuadra(xm, h * .88, .74, w, w * 1.04, rg, .20, .018, .08); obenques(k, xm, h * .88, .20, 3, 0); gallardete((xm, 0, h + .02), .40, .11)
    for px, py in ((.52, 0), (-.42, 0), (-1.38, 0)): columna(V((px, py, k.zc)), V((px, py, 1.0 if px > -1 else 1.12)), .014, 'hierro', None, 6); torno('brasero', [(.02, -.05), (.07, .02), (.075, .05)], 8, 'hierro', Matrix.Translation((px, py, 1.03 if px > -1 else 1.15))); torno('luz', [(.06, .03), (.045, .10), (0, .20)], 7, 'fuego', Matrix.Translation((px, py, 1.03 if px > -1 else 1.15))); anota('faroles', V((px, py, 1.10 if px > -1 else 1.22)))
    DATOS['proa'] = [x + .20, z + .55, 0]; gente(k, k.zc + .075, .22, .80, 10, ('hierro', 'negro', 'craneo'), 'hierro')
def argo():
    k = galera('dorada', L=3.6, B=.74, base=.38, sube=.30, popa_sube=.36, remos=14, largo=1.0, baja=.14, molduras=(0, .10, .22), franjas=[(.015, .09, 'rojo')], regala='l_dorada', rema=(.18, .80), T=.18)
    x = k.L / 2; z = k.borda(1); k.ojo(.895, .36, .085, 'azul'); k.escudos(.18, .74, 13, [('oro', 'bronce')], .058, .03)
    q = curva([(x - .10, 0, z - .14), (x + .03, 0, z + .14), (x - .02, 0, z + .40)], 14); tubo('roda', q, .06, 'l_dorada', False, 9, [.070 - .0018 * i for i in range(15)])
    for i, (dx, dy, dz) in enumerate([(.28, 0, .06), (.18, .10, .16), (.18, -.10, .16), (.02, 0, .28), (-.13, .08, .15), (-.13, -.08, .15)]):  # la rama del roble de Dodona, que hablaba
        a = q[-1]; b = a + V((dx, dy, dz)); r = curva([a, a.lerp(b, .5) + V((0, 0, .05)), b], 8); tubo('rama', r, .03, 'l_dorada', False, 6, [.034 - .003 * j for j in range(9)])
        for j in range(9): h = r[3 + j % 6] + V((random.uniform(-.06, .06), random.uniform(-.06, .06), random.uniform(-.02, .07))); d = V((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-.2, 1))).normalized(); w = d.orthogonal(); rejilla('hoja', lambda u, v: h + d * .17 * v + w * (u - .5) * .11 * sen(pi * min(1, v + .12)) * (1 + .3 * sen(v * 18)), 3, 7, 'oro' if j % 3 else 'hoja')
    p = curva([(-x + .06, 0, k.borda(0) - .08), (-x - .14, 0, k.borda(0) + .18), (-x - .08, 0, k.borda(0) + .46)], 16); tubo('codaste', p, .05, 'l_dorada', False, 9, [.058 - .0016 * i for i in range(17)]); voluta(p[-1], .11, -1, 1.5, .032, 'oro')
    # el vellocino, colgado sobre la borda de proa
    for l in (1, -1): rejilla('vellocino', lambda u, v: (lambda s, h: (k.en(s, h, l, .022 + .016 * sen(pi * u) * sen(pi * v))[0] if v > .28 else k.p(s, 1, l) + V((0, -l * (.28 - v) * .9, .03 + .10 * (.28 - v)))))(.775 + .115 * (u - .5) * (1 + .35 * cos(v * 9)), k.borda(.775) + .02 - max(0, v - .28) * .46), 14, 16, 'lana')
    figura([((0, .0, .0), (.07, 0, -.02), .050, .032), ((-.02, .03, .03), (-.05, .07, .035), .020, .018), ((-.05, .07, .035), (-.02, .10, .0), .018, .014), ((-.02, .10, .0), (.03, .09, .02), .014, .008), ((-.06, 0, .0), (-.24, 0, -.02), .075, .06)], 'lana', lugar((1.10, 0, k.borda(.8) + .07), 1.2))
    aparejo(k, .02, 2.45, 1.62, z0=.86); gallardete((.02, 0, 2.47), .60, .12); gallardete((-x + .02, 0, 1.36), .22, .07); DATOS['proa'] = [x + .10, .22, 0]; gente(k, k.zc + .075, .20, .72, 12, ('bronce', 'blanco', 'rojo'), 'bronce')
def dromon():
    k = galera('roble', L=3.7, B=.72, base=.42, sube=.24, popa_sube=.34, remos=16, largo=.98, baja=.15, filas=2, molduras=(0, .10, .20), franjas=[(.015, .09, 'rojo')], regala='oro', rema=(.16, .84), T=.18)
    x = k.L / 2; z = k.borda(1); leon(lugar((x + .06, 0, z + .16), 1.85, .0), 'oro', False); q = curva([(x - .14, 0, z - .12), (x - .02, 0, z + .04), (x - .02, 0, z + .18)], 8); tubo('roda', q, .08, 'l_oscura', False, 9); columna(V((x + .16, 0, z + .11)), V((x + .34, 0, z + .11)), .030, 'bronce', .038, 10)
    p = curva([(-x + .04, 0, k.borda(0) - .06), (-x - .13, 0, k.borda(0) + .20), (-x - .06, 0, k.borda(0) + .46)], 14); tubo('codaste', p, .045, 'l_oscura', False, 8); voluta(p[-1], .10, -1, 1.5, .030, 'oro'); k.escudos(.17, .83, 15, [('rojo', 'oro'), ('oro', 'rojo')], .058, .03)
    # castillo de madera con almenas, junto al palo
    xc = -.30; w = .50; caja('castillo', (xc, 0, k.zc + .28), (.46, w, .56), 'l_roble')
    for h in (.10, .40, .58): caja('faja', (xc, 0, k.zc + h), (.49, w + .03, .028), 'l_oscura')
    for i in range(4):
        for l in (1, -1): caja('almena', (xc + (i - 1.5) * .135, l * w / 2, k.zc + .645), (.075, .04, .10), 'l_roble'); caja('almena', (xc + l * .23, (i - 1.5) * .145, k.zc + .645), (.04, .075, .10), 'l_roble')
    for l in (1, -1): [caja('saetera', (xc + d, l * (w / 2 + .003), k.zc + .27), (.022, .01, .12), 'oscuro') for d in (-.13, 0, .13)]
    caja('puerta', (xc + .232, 0, k.zc + .12), (.01, .12, .22), 'l_oscura')
    aparejo(k, .42, 2.50, 1.35, z0=.90); aparejo(k, -.98, 1.90, .92, 'menor', .90, est=False); gallardete((.42, 0, 2.52), .50, .12); gallardete((-.98, 0, 1.92), .40, .10); DATOS['proa'] = [x + .36, round(z + .11, 3), 0]
    gente(k, k.zc + .075, .52, .86, 7, ('rojo', 'bronce'), 'bronce'); marineros = [marinero((xc + a, b, k.zc + .57), 'rojo', 'bronce') for a, b in ((-.1, .1), (.1, -.1), (.12, .14))]
def barcasolar():
    k = galera('dorada', L=3.3, B=.74, base=.34, sube=.36, popa_sube=.40, potencia=2.6, remos=3, largo=1.05, baja=.05, molduras=(0, .085, .20), franjas=[(.01, .08, 'turquesa'), (.215, .245, 'azul')], regala='oro', rema=(.08, .24), T=.17, pasarela=False)
    x = k.L / 2; z = k.borda(1); k.ojo(.90, .38, .080, 'turquesa')
    for sg, zz, alto, r in ((1, z, .74, .20), (-1, k.borda(0), .60, .15)):
        q = curva([(sg * (x - .10), 0, zz - .14), (sg * (x + .10), 0, zz + .20), (sg * (x + .06), 0, zz + alto)], 18); tubo('tallo', q, .06, 'l_dorada', False, 10, [.070 - .0022 * i for i in range(19)]); loto(q[-1] + V((0, 0, .05)), q[-1] - q[-3], .62 if sg > 0 else .48)
        for i in (5, 8, 11, 14): torno('anilla', [(.045, -.014), (.072 - .0020 * i, -.010), (.072 - .0020 * i, .010), (.045, .014)], 10, 'turquesa' if i % 2 else 'oro', Matrix.LocRotScale(q[i], V((0, 0, 1)).rotation_difference((q[i + 1] - q[i - 1]).normalized()), None))
    # templete con el disco solar
    xc = -.52; caja('basa', (xc, 0, k.zc + .05), (.66, .50, .07), 'oro')
    for a in (-.27, 0, .27):
        for l in (1, -1): columna(V((xc + a, l * .20, k.zc + .08)), V((xc + a, l * .20, k.zc + .56)), .020, 'oro', .024, 8); torno('capitel', [(.024, 0), (.045, .05), (.02, .055)], 8, 'turquesa', Matrix.Translation((xc + a, l * .20, k.zc + .52)))
    for h, t, m in ((.60, .06, 'oro'), (.655, .05, 'azul'), (.70, .045, 'oro')): caja('techo', (xc, 0, k.zc + h), (.66 + (h - .6) * .6, .50 + (h - .6) * .6, t), m)
    for l in (1, -1): rejilla('cortina', lambda u, v: V((xc + (u - .5) * .50, l * (.205 + .012 * sen(u * 40)), k.zc + mezcla(.55, .12, v))), 28, 3, 'blanco')
    sol = V((xc, 0, k.zc + .94)); bola(sol, .165, 'vidrio', 20); tubo('cuernos', [sol + V((0, .20 * cos(a), .20 * sen(a))) for a in [mezcla(-pi * 1.18, pi * .18, i / 24) for i in range(25)]], .02, 'oro', False, 8, [.008 + .020 * sen(pi * i / 24) for i in range(25)]); anota('faroles', sol)
    for l in (1, -1): ala_ = [rejilla('pluma', lambda u, v, a=a, i=i: sol + V((.01, l * (.17 + .34 * v) * cos(a), -.10 + (.17 + .34 * v) * sen(a) * .8)) + V((0, -l * sen(a), cos(a))) * (u - .5) * .075 * sen(pi * min(1, .3 + v * .68)), 3, 6, 'turquesa' if i % 3 == 1 else 'oro') for i, a in enumerate([-.35 + .17 * j for j in range(7)])]
    aparejo(k, .35, 2.40, 1.50, z0=.92, est=False); aparejo(k, -1.12, 1.75, .80, 'menor', .92, est=False, sube=.07, panza=.15); gallardete((.35, 0, 2.42), .60, .13); gallardete((-1.12, 0, 1.77), .30, .08); loto(V((.35, 0, 2.44)), (0, 0, 1), .22, 2); DATOS['proa'] = [sol.x, round(sol.z, 3), 0]
    gente(k, k.zc + .02, .55, .84, 6, ('blanco', 'oro', 'turquesa'), 'azul')

velamen.pintar(BARCO, OBRA + '/velas.png'); ATLAS.update(velamen.ATLAS); globals()[BARCO](); botar(BARCO)
