# Viste a Balduino IV según las vistas de Diego: máscara de plata, cofia y velo blancos, corona de lises, sobreveste con la cruz de Jerusalén sobre la cota de malla, capa prendida con dos broches, brazales de oro, botas altas y la espada de cruceta curva.
from prusia import botas_altas
from ropero import *
PX = ZO / 610; alt = lambda y: ZO - (y - 112) * PX  # metros por píxel de la vista equipada de frente: ojos en la fila 112 y suelas en la 722
CREMA, HILO = ((.42, .345, .26), (.69, .60, .485)), (.50, .235, .026)
material('lana_b', 'tela', *CREMA); material('velo_b', 'tela', (.46, .39, .31), (.73, .65, .545)); material('hilo_b', 'tela', (.30, .125, .015), (.56, .285, .045)); material('oro_b', 'metal', (.36, .185, .036), (.84, .52, .14)); material('plata_b', 'metal', (.15, .148, .146), (.43, .42, .41), rug=(.30, .46))
material('guante_b', 'cuero', (.50, .45, .39), (.78, .73, .66)); material('cinto_b', 'cuero', (.050, .024, .012), (.155, .080, .042)); material('perla_b', 'laca', (.62, .56, .48), (.86, .80, .71), rugosidad=.22); material('hoja_b', 'metal', (.40, .40, .41), (.76, .76, .77))
material('bota_p', 'cuero', (.026, .013, .008), (.085, .042, .025)); material('suela_p', 'cuero', (.018, .011, .008), (.058, .036, .025))  # las de las botas de prusia.py, en castaño

# --- dibujos
def roleo(d, e, x0, x1, yc, h, T):
    """Cenefa de roleos entre x0 y x1: volutas encadenadas, una por arriba y otra por abajo, con una hoja en cada junta."""
    for i in range(-1, round((x1 - x0) / T) + 1):
        s = 1 if i % 2 else -1; cx = x0 + (i + .5) * T; P = []
        for t in range(61): t /= 60; a = math.radians(180 - 430 * t); r = 1 - .70 * t ** .9; P.append((cx + T * .52 * r * math.cos(a), yc - s * h * .47 * r * math.sin(a)))
        for a, b in zip(P, P[1:]): d.line(e(a, b), fill=255, width=round(.07 * h * 4)); q = .048 * h; d.ellipse(e((b[0] - q, b[1] - q), (b[0] + q, b[1] + q)), fill=255)
        q = .10 * h; d.ellipse(e((P[-1][0] - q, P[-1][1] - q), (P[-1][0] + q, P[-1][1] + q)), fill=255)
        lobulo(d, e, cx + T * .5, yc + s * h * .10, 0 if s > 0 else 180, .36 * h, .075 * h)
def potenzada(x, y, r, pon):
    """Las barras de la cruz de Jerusalén: pon(x0, y0, x1, y1) coloca cada una."""
    for a, b, c, f in ((-.125, -.80, .125, .80), (-.80, -.125, .80, .125), (-.37, .78, .37, 1), (-.37, -1, .37, -.78), (.78, -.37, 1, .37), (-1, -.37, -.78, .37)): pon(x + a * r, y + b * r, x + c * r, y + f * r)
    for sx in (1, -1):
        for sy in (1, -1):
            cx, cy = x + sx * .55 * r, y + sy * .55 * r; g, k = .25 * r, .065 * r; pon(cx - g, cy - k, cx + g, cy + k); pon(cx - k, cy - g, cx + k, cy + g)
im, d, e, fin_d = lienzo_('cenefa', 256, 128)  # la del bajo y los cantos: roleos entre dos filetes; se repite a lo largo
for y0, y1 in ((0, 13), (115, 128)): d.rectangle(e((0, y0), (256, y1)), fill=255)
roleo(d, e, 0, 256, 64, 84, 64); fin_d()
im, d, e, fin_d = lienzo_('cinto', 128, 64)  # rombos y hojas del cinturón
for x in (-64, 0, 64, 128): d.line(e((x + 8, 32), (x + 32, 14), (x + 56, 32), (x + 32, 50), (x + 8, 32)), fill=255, width=9); lobulo(d, e, x + 26, 32, 90, 12, 4); d.line(e((x + 56, 32), (x + 72, 32)), fill=255, width=7)
for y in (3, 61): d.line(e((0, y), (128, y)), fill=255, width=7)
fin_d()
im, d, e, fin_d = lienzo_('brazal', 512, 512)  # el brazal desenrollado, del codo (arriba) a la muñeca: medallón con la cruz, palma de acanto y roleos entre junquillos
for y0, h in ((0, 62), (452, 60)):
    for y in (y0 + 5, y0 + h - 5): d.line(e((0, y), (512, y)), fill=255, width=20)
    roleo(d, e, 0, 512, y0 + h / 2, h * .60, 32)
cx, cy = 256, 222; borde = [(cx + (92 + 13 * abs(math.cos(2 * t)) ** .6) * math.sin(t), cy - (128 + 16 * abs(math.cos(2 * t)) ** .6) * math.cos(t)) for t in [2 * math.pi * i / 120 for i in range(121)]]
for x0 in (0, 512):  # la palma de detrás
    d.line(e((x0, 440), (x0, 110)), fill=255, width=20); lobulo(d, e, x0, 130, 0, 60, 13)
    for y, k in ((430, 110), (345, 118), (255, 112), (175, 78)): [acanto(d, e, x0, y, s, k, 20) for s in (1, -1)]
for s in (1, -1):
    for y, k, g in ((436, 120, 6), (330, 96, 16), (118, 58, 30)): acanto(d, e, cx + s * mezcla(24, 128, paso(440, 300, y)), y, s, k, g)
d.polygon(e(*borde), fill=0); d.line(e(*borde), fill=255, width=22, joint='curve')
for g in (0, 90, 180, 270): r = math.radians(g); lobulo(d, e, cx + 74 * math.sin(r), cy - 104 * math.cos(r), g, 26, 9)
potenzada(cx, cy, 70, lambda a, b, c, f: d.rectangle(e((a, b), (c, f)), fill=255)); lobulo(d, e, 256, 452, 0, 74, 13); fin_d()
material('cenefa_t', 'tela', *CREMA, dibujo='cenefa', tinta=HILO, realce=2.4); material('cinto_t', 'laca', (.050, .024, .012), (.140, .070, .036), dibujo='cinto', tinta=(.50, .27, .065), realce=1.2, rugosidad=.55); material('cota_b', 'malla', (.03, .03, .035), (.30, .30, .32), aros=95.); material('brazal_t', 'metal', (.155, .078, .018), (.36, .195, .050), dibujo='brazal', tinta=(.92, .60, .18), realce=3.)
ACABADO['detalle'] = (1.7, ['cenefa_t', 'cinto_t', 'brazal_t', 'plata_b']); ACABADO['costuras'] = (1.35, .003); ACABADO['ojos'] = (1., .74, .42); ACABADO['piel'] = dict(valor=.55, sat=.5, tinte=(1., .95, .9)); random.seed(4)
def cruz(M, r, mat, peso, alto):
    """Cruz de Jerusalén en relieve sobre M(x, y, alto)."""
    def pon(a, b, c, f):
        q = min(c - a, f - b) * .16; X = [a, a + q, *[mezcla(a + q, c - q, i / 6) for i in range(1, 6)], c - q, c]; Y = [b, b + q, *[mezcla(b + q, f - q, i / 6) for i in range(1, 6)], f - q, f]
        o = rejilla('cruz', lambda u, v: (lambda i, j: M(X[i], Y[j], -.001 if i in (0, 8) or j in (0, 8) else alto))(round(u * 8), round(v * 8)), 8, 8, mat); pesar(saca(o), peso)
    potenzada(0, 0, r, pon)

# --- cota de malla: la de debajo hasta la muñeca y la de mangas cortas con su vivo de oro
prenda('cota', 'cota_b', alt(596), ZN - .01, .007, 1.96, (.070, .06), 4); prenda('cota_c', 'cota_b', ZT - .03, ZN - .02, .017, .70, (.080, .07), 6)
bm = bmesh.new(); bm.from_mesh(bpy.data.objects['cota_c'].data)
for z_ in bordes(bm):
    if min(abs(p.x) for p in z_) > .2: pesar(tubo('vivo', suave(z_, 6, True), .0075, 'oro_b', True, 8), pesos_cuerpo)
bm.free()
botas_altas(574)

# --- sobreveste sin mangas con vivos en las sisas, su falda de pliegues y la cenefa del bajo
prenda('sayo', 'lana_b', ZT - .02, ZN - .005, .026, .015, (.082, .060), 14); SY = superficie('sayo'); bm = bmesh.new(); bm.from_mesh(bpy.data.objects['sayo'].data)
for z_ in bordes(bm):
    if max(abs(p.x) for p in z_) > .12 and min(abs(p.x) for p in z_) > .06: pesar(tubo('sisa', suave(z_, 3, True), .0052, 'lana_b', True, 8), pesos_cuerpo)
bm.free()
# las telas llevan un centímetro de grueso: más finas, su propia sombra las salpica de motas en el juego
def w_falda(p): k = paso(alt(325), alt(440), p.z); i = paso(-.075, .075, p.x); return {'pelvis': 1 - k, 'thigh_l': k * i, 'thigh_r': k * (1 - i)}  # sigue a los muslos, que si no la atraviesan al dar el paso
NU_, NV_ = 120, 18; MUS = superficie('cota')[0];  YF = [mezcla(322, 520, j / (NV_ - 3)) for j in range(NV_ - 2)] + [529, 538, 547]
def falda(u, y, mas=0):
    a = 2 * math.pi * u; z = alt(y); v = paso(318, 540, y); W_, D_, B_ = [k * PX for k in (88, 67, 52)]; c = math.cos(a); r1 = 1 / math.sqrt((math.sin(a) / W_) ** 2 + (c / (D_ if c > 0 else B_)) ** 2); r0 = talle(a, ZT) + .024; k = max(0, y - 322) / 225
    r = max(mezcla(r0, r1, k ** .8), talle(a, max(z, ZC)) + .020, *([math.hypot(q.x, q.y - cen(a, 0, z).y) + .006 + .022 * min(1, 3 * k)] if (q := MUS.ray_cast(cen(a, .5, z), cen(a, 0, z) - cen(a, .5, z), .5)[0]) else [])); f = math.sin(17 * a + 1.3 * math.sin(3 * a + .6)) + .45 * math.sin(9 * a + 2); return cen(a, r + mas + mezcla(.0030, .0190, k ** .7) * f, z)
FA = [[falda(i / NU_, y) for y in YF] for i in range(NU_ + 1)]; HEM = largos([f_[-1] for f_ in FA]); NF = round(HEM[-1] / .240)
pano('falda', FA, lambda i, j: ('cenefa_t', lambda a, b: (HEM[a] / HEM[-1] * NF, (b - NV_ + 3) / 3)) if j >= NV_ - 3 else ('lana_b', None), w_falda, .010, True); pesar(tubo('falda_r', [falda(i / NU_, 547, .002) for i in range(NU_)], .0048, 'hilo_b', True, 6), w_falda)
MP = lambda x, y, m=0: ante(SY[0], x, y, .004 + m); cruz(lambda x, y, m=0: MP(x, alt(252) + y, m), 38 * PX, 'hilo_b', rigido, .0045)

# --- cinturón de cuero labrado con hebilla y la punta que cuelga
CR_ = lambda a, z: talle(a, ZT) + .036; Z0, Z1 = alt(316), alt(337)
pano('cinto', [[cen(2 * math.pi * i / 72, CR_(2 * math.pi * i / 72, 0) + .003 * math.sin(math.pi * j / 3), mezcla(Z0, Z1, j / 3)) for j in range(4)] for i in range(73)], lambda i, j: ('cinto_t', lambda a, b: (a / 72 * 9, b / 3)), tronco, .005)
for z in (Z0, Z1): pesar(tubo('cinto_r', [cen(2 * math.pi * i / 72, CR_(2 * math.pi * i / 72, 0) + .003, z) for i in range(72)], .0036, 'cinto_b', True, 6), tronco)
fr = lambda y: -max(CR_(0, 0) + .006, -falda(0, y).y, -falda(.012, y).y, -falda(.988, y).y) - .007; YL = [320 + 145 * j / 22 for j in range(23)]; YL_ = suave([fr(y) for y in YL], 3)
w_lengua = lambda p: {'pelvis': 1 - (k := paso(alt(325), alt(440), p.z)), 'thigh_l': k / 2, 'thigh_r': k / 2}
def lengua(x, j, m=0): return V((x, YL_[j] - m, alt(YL[j])))
pano('lengua', [[lengua((i / 4 - .5) * .042, j, .004) for j in range(23)] for i in range(5)], lambda i, j: ('cinto_t', lambda a, b: (b / 22 * 5.2, a / 4)), w_lengua, .005)
zp, yp = alt(465), YL_[-1] - .004; tope = [(-.024, .030), (.024, .030), (.026, .012), (.022, -.012), (0, -.052), (-.022, -.012), (-.026, .012)]
o = rejilla('contera', lambda u, v: V((tope[round(u * 7) % 7][0] * v, yp - .008 * (1 - v ** 3), zp + tope[round(u * 7) % 7][1] * v)), 7, 4, 'oro_b', True); pesar(saca(o), w_lengua); pesar(tubo('contera_r', [V((x, yp - .002, zp + z)) for x, z in tope for _ in (0, 1, 2)], .0042, 'oro_b', True, 6), w_lengua)
for s in (1, -1): pesar(tubo('contera_h', [V((s * x, yp - .0085, zp + z)) for x, z in ((0, -.030), (.010, -.004), (.013, .016), (.004, .012))], .0024, 'oro_b', False, 5), w_lengua)
hx = V((0, fr(320) - .007, alt(326.5))); an, al = .032, .036
pesar(tubo('hebilla', [hx + V((sx * an, 0, sz * al)) for sx, sz in ((-1, -1), (0, -1.02), (1, -1), (1.02, 0), (1, 1), (0, 1.02), (-1, 1), (-1.02, 0)) for _ in (0, 1, 2, 3)], .0072, 'oro_b', True, 8), tronco); pesar(tubo('hebilla_p', [hx + V((-an, -.003, 0)), hx + V((.012, -.008, 0))], .0050, 'oro_b', False, 6), tronco)

# --- guantes blancos y brazales
for l in 'lr':
    h, m = H['lowerarm_' + l], H['hand_' + l]; da = (m - h).normalized(); LA = (m - h).length; w = lambda p, l=l: {'lowerarm_' + l: 1}
    bm = trozo(lambda c, h=h, da=da, LA=LA, s=1 if l == 'l' else -1: c.x * s > .2 and (c - h).dot(da) > .84 * LA, [lambda c, h=h, da=da, LA=LA: .88 * LA - (c - h).dot(da)], .0035, 1, None, 0); pesar(objeto('guante_' + l, bm, 'guante_b'), pesos_cuerpo)
    dorso = (H['middle_01_' + l] - m).normalized().cross((H['index_01_' + l] - H['pinky_01_' + l]).normalized()); dorso = -dorso if dorso.z < 0 else dorso; x = V((0, -1, 0)); x = (x - da * x.dot(da)).normalized(); u0 = math.atan2(dorso.dot(da.cross(x)), dorso.dot(x)) / (2 * math.pi)
    S = cana(l, 'lowerarm', 'hand', .24, .93, .016, lambda t: .004 + .012 * (1 - t) ** 2 + .003 * paso(.85, 1, t), 48, 16)
    pano('brazal', [[S(u0 + i / 48 - .5, j / 16) for j in range(17)] for i in range(49)], lambda i, j: ('brazal_t', lambda a, b: (a / 48, b / 16)), w, .004)
    for v, r in ((0, .0062), (.125, .0040), (.880, .0040), (1, .0062)): pesar(tubo('brazal_r', [S(i / 48, v, .002) for i in range(48)], r, 'oro_b', True, 8), w)

# --- cofia ceñida, que deja libre la máscara, con sus vueltas en el cuello
concha('cofia', 'velo_b', lambda g: ZO + interpola([(0, .066), (30, .062), (40, .040), (46, -.020), (50, -.090), (57, -.150), (180, -.160)], abs(g))[0], .014, .02)
CUE = [(150, 25, 40, 16), (157, 32, 53, 22), (166, 37, 52, 27), (176, 43, 50, 30), (186, 51, 51, 32), (196, 59, 54, 32)]; NG = 64
def gola(u, v, m=0):
    a = 2 * math.pi * u; y = mezcla(150, 196, v); W_, D_, B_ = [k * PX for k in interpola(CUE, y)]; c = math.cos(a); yc = (B_ - D_) / 2; h = (B_ + D_) / 2; f = math.sin(2 * math.pi * (4.2 * v + .55 * math.sin(a + .7) + .25 * math.sin(2 * a))); k = .0055 * min(1, 5 * v, 5 * (1 - v)) * f + m
    return V(((W_ + k) * math.sin(a), yc - (h + k) * c, alt(y) + .012 * c * v))
GO = [[fuera_piel(gola(i / NG, j / 20), .008) for j in range(21)] for i in range(NG)]; GO = [[(GO[i - 1][j] + GO[i][j] * 2 + GO[(i + 1) % NG][j]) / 4 for j in range(21)] for i in range(NG)]
o = rejilla('gola', lambda u, v: GO[round(u * NG) % NG][round(v * 20)], NG, 20, 'velo_b', True); grosor(o, .004); pesar(o, lambda p: {'neck_01': (k := .8 * paso(alt(188), alt(158), p.z)), 'spine_03': 1 - k})

# --- máscara de plata con el canto y los párpados dorados
hueco = lambda c: 1 - ((abs(c.x) - .0315) / .0165) ** 2 - ((c.z - ZO - .0005 - .05 * (abs(c.x) - .0315)) / .0074) ** 2
bm = trozo(lambda c: ZO - .16 < c.z < ZO + .10 and c.y < CR.y + .01, [lambda c: ZO - .132 - c.z, lambda c: c.y - (CR.y - .012), lambda c: c.z - ZO - .080, hueco], .0050, 1); LM = bordes(bm)
for _ in range(14): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary and (ZO - .100 < v.co.z < ZO - .058 and abs(v.co.x) < .040 or v.co.z > ZO + .022 or abs(v.co.x) > .045)], factor=.4, use_axis_x=True, use_axis_y=True, use_axis_z=True)  # el metal no copia las grietas de los labios
pesar(objeto('mascara', bm, 'plata_b'), cabeza)
for z_ in LM: ojo = max(abs(p.x) for p in z_) < .06; pesar(tubo('mascara_r', z_, .0012 if ojo else .0030, 'oro_b', True, 5), cabeza)

MK, COF_ = superficie('mascara')[0], [*superficie('cofia', 'gola')]
def ribete(u, v):  # la tela que va del borde de la cofia al contorno de la cara y la abraza
    a = 2 * math.pi * u; x, z = math.sin(a), math.cos(a); p = V((.0655 * x, 0, ZO - .029 + .088 * z)); q = V((.0865 * x, 0, ZO - .031 + .108 * z)); p.y = ante(MK, p.x, p.z, .0005).y
    q.y = min(k[0].y for t in COF_ if (k := t.ray_cast(V((q.x, -.7, q.z)), V((0, 1, 0))))[0]) + .004; p.y = min(p.y, -.09); m = p.lerp(q, v); m.y -= .011 * math.sin(math.pi * v) ** .6; return m
RB = [[ribete(i / 48, j / 6 * .98) for j in range(7)] for i in range(48)]
for _ in range(2): RB = [[V((p.x, (RB[i - 1][j].y + 2 * p.y + RB[(i + 1) % 48][j].y) / 4, p.z)) for j, p in enumerate(f_)] for i, f_ in enumerate(RB)]
o = rejilla('ribete', lambda u, v: RB[round(u * 48) % 48][round(v * 6)], 48, 6, 'velo_b', True); grosor(saca(o), .003); pesar(o, cabeza)

# --- capa: abierta por delante, prendida en los hombros; ex es el canto, W el costado, B la espalda y F lo que el canto se adelanta
FILAS_M = [(y, *[k * PX for k in q]) for y, *q in ((166, 28, 50, 30, 30), (180, 38, 74, 46, 44), (195, 43, 92, 56, 46), (215, 50, 104, 69, 40), (250, 66, 112, 76, 20), (300, 80, 120, 82, 0), (400, 92, 131, 89, -12), (500, 98, 141, 97, -16), (600, 104, 149, 112, -18), (665, 108, 154, 122, -20))]
MV = 34; YV = [mezcla(166, 643, (j / (MV - 3)) ** 1.15) for j in range(MV - 2)] + [650, 658, 665]; CANTO, FIL = 4, 3
def manto_(u, y): ex, W_, B_, F_ = interpola(FILAS_M, y); a0 = math.asin(min(.98, ex / W_)); D = (B_ + F_) / (1 + math.cos(a0)); a = mezcla(-a0, a0 - 2 * math.pi, u); return V((W_ * math.sin(a), B_ - D - D * math.cos(a), alt(y)))
def reparte(y, n=116):
    l = [manto_(i / 200, y) for i in range(201)]; L = largos(l); t = L[-1]; an = .050; s = [an * k / CANTO for k in range(CANTO + 1)]; s += [mezcla(an, t / 2, k / (n // 2 - CANTO)) for k in range(1, n // 2 - CANTO + 1)]; s += [t - x for x in reversed(s[:-1])]; r = []
    for x in s: k = next((k for k in range(200) if L[k + 1] >= x - 1e-9), 199); r.append((k + (x - L[k]) / max(1e-9, L[k + 1] - L[k])) / 200)
    return r
SU = [reparte(y) for y in YV]; MU = len(SU[0]) - 1; M0 = [[manto_(SU[j][i], y) for j, y in enumerate(YV)] for i in range(MU + 1)]; APOYO_ = [arbT, *SY, *superficie('gola', 'cota_c')]
def fuera_m(p, sep=.013):
    for t in APOYO_:
        q, m, _, dd = t.find_nearest(p)
        if q and p.z > ZH - (.16 if p.y < .04 else .04) and dd < .10:
            m = m if m.dot(q - V((0, -.03, min(q.z, ZH - .08)))) > 0 else -m
            if (p - q).dot(m) < sep: p = p + m * (sep - (p - q).dot(m))
    return p
for _ in range(10):
    M0 = [[fuera_m(p) for p in f_] for f_ in M0]; M0 = [[(M0[max(0, i - 1)][j] + M0[min(MU, i + 1)][j] + M0[i][max(0, j - 1)] + M0[i][min(MV, j + 1)] + M0[i][j] * 4) / 8 if 0 < i < MU and j < MV - 4 and YV[j] < 330 else M0[i][j] for j in range(MV + 1)] for i in range(MU + 1)]
    M0 = [[(p + V((-(e := M0[MU - i][j]).x, e.y, e.z))) / 2 for j, p in enumerate(f_)] for i, f_ in enumerate(M0)]  # los dos lados, iguales
BRO = 42 * PX, alt(197)
def pliega(i, j):  # del broche salen los pliegues que rodean el hombro; por la espalda cuelgan en ondas de hombro a hombro y abajo caen a plomo
    p = M0[i][j]; n = V((p.x, p.y - .05, 0)).normalized(); y = YV[j]; q = min(i, MU - i); t = i / MU; libre = paso(CANTO, CANTO + 6, q); abajo = paso(270, 560, y)
    b = V((math.copysign(BRO[0], p.x), M0[0][5].y, BRO[1])); v_ = p - b; an = math.atan2(-v_.z, math.hypot(v_.x, v_.y)); atras = paso(-.04, .03, p.y); h = 1 - paso(ZH - .20, ZH - .42, p.z)
    radial = .0170 * math.sin(2 * math.pi * 4.2 * an + .6) * paso(.015, .09, v_.length) * h * (1 - atras) * (1 - paso(.16, .25, v_.length)) * libre; onda = .0170 * math.sin(2 * math.pi * (p.z - 2.2 * p.x * p.x) / .23) * atras * libre * (1 - paso(ZH - .30, ZH - .62, p.z)) * paso(ZN + .01, ZN - .05, p.z)
    return p + (n + V((0, 0, .5 * h))).normalized() * (radial + onda) + n * .030 * libre * abajo * math.sin(2 * math.pi * 9.5 * t + .9 * math.sin(9 * t))
MA = [[pliega(i, j) for j in range(MV + 1)] for i in range(MU + 1)]; LARGO, BAJO = [largos(f_) for f_ in MA], largos([f_[MV] for f_ in MA]); NB = round(BAJO[-1] / .240)
def celda_m(i, j):
    q, lado_ = min(i, MU - 1 - i), i >= MU / 2
    if j >= MV - FIL: return 'cenefa_t', lambda a, b: (BAJO[a] / BAJO[-1] * NB, (b - MV + FIL) / FIL)
    if q < CANTO: return 'cenefa_t', lambda a, b: (LARGO[a][b] / .190, (MU - a if lado_ else a) / CANTO)
    return 'lana_b', None
# los dos delanteros cuelgan de un hueso en el hombro, que animar.py abre al alzar el brazo; la espalda, de cinco filas de huesos que mueve capa.ts
for s, l in ((1, 'l'), (-1, 'r')): cadena('manto' + l, [V((s * .15, -.02, ZH + .03)), V((s * .17, -.05, ZH - .30))], 'spine_03')
COLS = (-112, -146, 180, 146, 112); ZS = [mezcla(ZH - .04, alt(665) + .01, i / 5) for i in range(6)]
def en_m(g, z):
    a = math.radians(g % 360); l = [M0[i][min(range(MV + 1), key=lambda j: abs(alt(YV[j]) - z))] for i in range(MU + 1)]; p = min(l, key=lambda p: abs((math.atan2(p.x, -(p.y - .05)) - a + math.pi) % (2 * math.pi) - math.pi)); return V((p.x, p.y, z))
for c, g in enumerate(COLS): cadena(f'capa{c + 1}', [en_m(g, z) for z in ZS], 'spine_03')
def w_manto(p):
    s, l = (1, 'l') if p.x > 0 else (-1, 'r'); g = math.degrees(abs(math.atan2(p.x, -(p.y - .05)))); arriba_ = paso(ZH - .09, ZH + .02, p.z); atras = paso(72, 112, g); w = {'spine_03': arriba_ * .8, 'clavicle_' + l: arriba_ * .2}
    def mas(h, x): w[h] = w.get(h, 0) + x * (1 - arriba_)
    m = .5 * paso(ZC, ZR, p.z); mas(f'manto{l}_1', (1 - atras) * (1 - m)); mas('pelvis', (1 - atras) * m)
    x = (1 - paso(112, 146, g)) if g < 146 else 0; y_ = paso(146, 180, g); c = {0: x, 1: (1 - x) if g < 146 else 1 - y_, 2: y_}; k = max(0, (ZS[0] - p.z) / (ZS[0] - ZS[5]) * 5); i = min(4, int(k)); f = paso(0, 1, min(1, k - i))
    for q, x in c.items():
        q = q + 1 if s < 0 else 5 - q
        for h, t in (('spine_03' if i == 0 else f'capa{q}_{i}', 1 - f), (f'capa{q}_{i + 1}', f)): mas(h, atras * x * t)
    return w
o = pano('capa', MA, celda_m, w_manto, .011, True); n = len(MA) - 1; o.data.materials.append(sastre.MATS['lana_b']); forro = len(o.data.materials) - 1
fuera_ = arbol_de(MA); cin = [(c, fuera_.find_nearest(c.center)) for c in o.data.polygons]
for c, (q, m, i, dd) in cin:  # por dentro la tela es lisa
    if dd < .003: c.material_index = forro
# banda que une los dos broches, y los broches con su cruz
CP = [*SY, *superficie('gola', 'capa')]; de = lambda x, z, m: V((x, min(k[0].y for t in CP if (k := t.ray_cast(V((x, -.6, z)), V((0, 1, 0))))[0]) - m, z)); xb, zb = BRO
BA = [[de((i / 16 * 2 - 1) * xb, zb + (.5 - j / 2) * .032, .005) for j in range(3)] for i in range(17)]; BA = [[V((p.x, sum(BA[max(0, min(16, i + k))][j].y for k in (-2, -1, 0, 1, 2)) / 5, p.z)) for j, p in enumerate(f_)] for i, f_ in enumerate(BA)]
pano('banda', BA, lambda i, j: ('cenefa_t', lambda a, b: (a / 16 * 2.6, b / 2)), rigido, .004)
for s in (1, -1):
    p = de(s * xb, zb, .008); q = mira(p, V((s * .25, -1, .25))); wb = {'spine_03': .85, 'clavicle_' + ('l' if s > 0 else 'r'): .15}; w = lambda _, wb=wb: wb; r = .0335
    pesar(torno('broche', [(0, .004), (r * .70, .004), (r * .76, .009), (r * .92, .011), (r, .006), (r, -.010), (0, -.010)], 32, 'oro_b', q), w)
    for g in range(4): R_ = q @ Matrix.Rotation(math.pi / 2 * g, 4, 'Z'); o = rejilla('broche_c', lambda u, v, R_=R_: R_ @ V(((2 * u - 1) * mezcla(.0022, .0085, v ** 1.6), mezcla(0, .0195, v), .0050 + .0045 * (1 - abs(2 * u - 1) ** 3))), 6, 6, 'oro_b'); pesar(saca(o), w)

# --- velo: sale de la corona, enmarca la cara y descansa en los hombros y la espalda
VEL = [(y, *[k * PX for k in q]) for y, *q in ((74, 30, 34, 38), (95, 32, 38, 42), (112, 33, 41, 45), (140, 35, 46, 50), (165, 41, 54, 57), (185, 50, 66, 66), (205, 58, 78, 76), (222, 62, 84, 84))]; VU, VV = 72, 22; stm = arbol_de(MA)
def velo_(i, j):
    u = i / VU; v = j / VV; q = abs(2 * u - 1); y = mezcla(74, mezcla(204, 184, paso(.25, .97, q)), v); _, W_, B_ = interpola(VEL, y); a0 = math.radians(interpola([(74, 74), (95, 64), (112, 56), (140, 50), (165, 47), (200, 47)], y)[0]); D = B_ / 1.12; yc = mezcla(CR.y + .010, .004, paso(130, 200, y)); a = mezcla(-a0, a0 - 2 * math.pi, u)
    n = V((math.sin(a), -math.cos(a), 0)); f = paso(95, 170, y) * (.0085 * math.sin(2 * math.pi * 10.5 * u + 1.2 * math.sin(7 * u)) + .004 * math.sin(2 * math.pi * 23 * u)); return V((W_ * math.sin(a), yc - D * math.cos(a), alt(y))) + n * f
VE = [[velo_(i, j) for j in range(VV + 1)] for i in range(VU + 1)]; ALTO_E = arbol_de(MA)
def fuera_v(p):
    q, m, _, dd = stm.find_nearest(p)
    if q is not None and p.z < ZN + .03 and dd < .12: m = m if m.dot(q - V((0, .0, ZH - .20))) > 0 else -m; k = (p - q).dot(m); p = p + m * (.012 - k) if k < .012 else p
    h = ALTO_E.ray_cast(V((p.x, p.y, 3)), V((0, 0, -1)))
    return V((p.x, p.y, max(p.z, h[0].z + .012))) if h[0] and h[0].z - p.z < .07 else p
for _ in range(6): VE = [[fuera_v(p) for p in f_] for f_ in VE]; VE = [[(VE[max(0, i - 1)][j] + VE[min(VU, i + 1)][j] + VE[i][j - 1] + VE[i][min(VV, j + 1)] + VE[i][j] * 6) / 10 if 1 < i < VU - 1 and 5 < j else VE[i][j] for j in range(VV + 1)] for i in range(VU + 1)]
VE = [[fuera_v(p) for p in f_] for f_ in VE]; x_ = H['upperarm_l'].x
def w_velo(p): s = 'l' if p.x > 0 else 'r'; k = paso(ZH + .03, ZO - .07, p.z); c = .25 * paso(x_ * .5, x_, abs(p.x)); return {'head': k, 'spine_03': (1 - k) * (1 - c), 'clavicle_' + s: (1 - k) * c}
pano('velo', VE, lambda i, j: ('velo_b', None), w_velo, .010, True)

# --- la vuelta de la capa por la espalda: tres senos en U, de hombro a hombro, que se tragan el bajo del velo
DOR = [arbol_de(MA), arbol_de(VE)]
def seno(u, v):
    a = math.radians(mezcla(78, 282, u)); k = math.sin(math.pi * u); z = mezcla(ZN - .035 + .020 * k, ZH + .015 - .150 * k ** 1.5, v); c = V((0, -.01, z)); f = c + V((math.sin(a), -math.cos(a), 0)) * .5
    d = max((math.hypot(q.x, q.y + .01) for t in DOR if (q := t.ray_cast(f, c - f)[0])), default=.12); return c, V((math.sin(a), -math.cos(a), 0)), d
SN = [[seno(i / 48, j / 24) for j in range(25)] for i in range(49)]; R_ = [[q[2] for q in f_] for f_ in SN]
for _ in range(6): R_ = [[max(SN[i][j][2], (R_[max(0, i - 1)][j] + R_[min(48, i + 1)][j] + R_[i][max(0, j - 1)] + R_[i][min(24, j + 1)]) / 4) for j in range(25)] for i in range(49)]
def vuelta_(u, v): i, j = round(u * 48), round(v * 24); c, n, _ = SN[i][j]; k = min(1, 6 * u, 6 * (1 - u)); return c + n * (R_[i][j] + .004 + k * (.024 * abs(math.sin(math.pi * (3 * v ** .85 + .10 * math.sin(5 * u)))) ** .7 * (.55 + .45 * v)))
pano('vuelta', [[vuelta_(i / 48, j / 24) for j in range(25)] for i in range(49)], lambda i, j: ('lana_b', None), w_manto, .010, True)

# --- corona: aro con rombos y clavos, ocho lises y perlas entre ellas
eje_c = Matrix.Translation((0, CR.y + .004, ZO + .083)) @ Matrix.Rotation(math.radians(-4), 4, 'X'); RX, RY, ALTO = .106, .120, .048
def aro_(a, z, mas=0): k = 1 + .09 * z / ALTO; return eje_c @ V(((RX * k + mas) * math.sin(a), -(RY * k + mas) * math.cos(a), z - ALTO / 2))
o = rejilla('aro', lambda u, v: aro_(2 * math.pi * u, ALTO * v), 64, 3, 'oro_b', True); grosor(o, .004); pesar(o, cabeza)
for z, r in ((0, .0062), (ALTO * .17, .0028), (ALTO * .86, .0028), (ALTO, .0056)): pesar(tubo('aro_r', [aro_(2 * math.pi * i / 64, z, .002) for i in range(64)], r, 'oro_b', True, 6), cabeza)
for i in range(8):
    a = 2 * math.pi * i / 8; k = 1.55 if i == 0 else 1.25 if i % 2 == 0 else 1.0; c = aro_(a, ALTO); up = (aro_(a, ALTO * 1.5) - c).normalized(); fu = (aro_(a, ALTO, .02) - c).normalized(); lat = up.cross(fu).normalized(); en_l = lambda x, y, m=0, c=c, up=up, lat=lat, fu=fu, k=k: c + (lat * x + up * y + fu * m) * k
    def petalo(u, v, en_l=en_l): g = 2 * math.pi * u; w = interpola([(0, .0090), (.14, .0042), (.30, .0040), (.52, .0100), (.66, .0118), (.84, .0060), (1, .0004)], v)[0]; return en_l(w * math.cos(g), .052 * v, .0042 * math.sin(g) * min(1, w / .006))
    pesar(rejilla('lis', petalo, 10, 14, 'oro_b', True), cabeza)
    for s in (1, -1):
        l = [en_l(s * (.0135 - .0100 * math.cos(g)), .019 + .0125 * math.sin(g)) for g in [mezcla(-.5, 3.9, t / 12) for t in range(13)]]; pesar(tubo('lis_p', l, .004, 'oro_b', False, 6, [k * mezcla(.0030, .0054, paso(0, .6, t / 12)) for t in range(13)]), cabeza)
        l = [en_l(s * x, y) for x, y in ((.003, .011), (.012, .003), (.024, .0005))]; pesar(tubo('lis_b', l, .003, 'oro_b', False, 6, [k * r for r in (.0034, .0040, .0026)]), cabeza)
    pesar(tubo('lis_n', [en_l(x, .0165, .004) for x in (-.007, 0, .007)], .003 * k, 'oro_b', False, 6), cabeza)
    q = mira(aro_(a, ALTO * .5, .002), fu) @ Matrix.Diagonal((1, 1.12, 1, 1)); r = .0185 if i % 2 == 0 else .0130; pesar(rejilla('rombo', lambda u, v, q=q, r=r: q @ (V((math.cos(2 * math.pi * u), math.sin(2 * math.pi * u), 0)) * r * (1 - v) + V((0, 0, .0085 * min(1, v * 1.4) - .001))), 4, 3, 'oro_b', True), cabeza)
    b = 2 * math.pi * (i + .5) / 8; p = aro_(b, ALTO); u_ = (aro_(b, ALTO * 1.5) - p).normalized(); pesar(tubo('punta', [p, p + u_ * .014], .004, 'oro_b', False, 6, [.0100, .0034]), cabeza); esfera('perla', p + u_ * .0205, .0084, 'perla_b', cabeza)
    for db, r in ((0, .0062), (-.17, .0034), (.17, .0034)): esfera('clavo', aro_(b + db, ALTO * .5, .003), r, 'oro_b', cabeza)

# --- espada, en su propio hueso: hoja acanalada, cruceta vencida hacia la hoja, puño blanco encordado y pomo redondo con la cruz
q = agarre('r'); wa = en('arma'); LH, AH = .90, .0290
def hoja(u, v):
    F = ((-1, 0), (-.62, .62), (-.34, 1), (-.13, .42), (.13, .42), (.34, 1), (.62, .62), (1, 0), (.62, -.62), (.34, -1), (.13, -.42), (-.13, -.42), (-.34, -1), (-.62, -.62)); x, y = F[round(u * 14) % 14]; k = 1 - .30 * v if v < .86 else .742 * (1 - ((v - .86) / .14) ** 1.7) + .004; f = 1 if v < .72 else 1 - paso(.72, .84, v); y = y if abs(x) > .2 else math.copysign(mezcla(1, .42, f), y); return q @ V((x * AH * k, y * .0058 * (1 - .35 * v) * min(1, k * 1.6), .072 + LH * v))
pesar(rejilla('hoja', hoja, 14, 40, 'hoja_b', True), wa)
def cruceta(u, v): x = 2 * v - 1; r = ((-1, -1), (-1, 1), (1, 1), (1, -1))[round(u * 4) % 4]; h = .0135 * (1 + .30 * abs(x) ** 2); pico = .012 * max(0, 1 - abs(x) / .16); return q @ V((x * .122 + .006 * x * r[0], r[1] * .0135 * (1 - .15 * abs(x)), .066 + .046 * abs(x) ** 1.8 + r[0] * h + (pico if r[0] > 0 else 0)))
o = rejilla('cruceta', cruceta, 4, 24, 'oro_b', True); pesar(o, wa)
for s in (1, -1): pesar(torno('cruceta_t', [(0, .004), (.012, .002), (.0165, -.002), (.0165, -.010)], 4, 'oro_b', q @ Matrix.Translation((s * .127, 0, .112)) @ Matrix.Rotation(s * math.pi / 2, 4, 'Y')), wa)
for y_ in (1, -1):
    R_ = lambda x, z, y_=y_: q @ V((x, y_ * .0128, z + .066 + .046 * abs(x / .122) ** 1.8))
    for dz in (.0115, -.0115): pesar(tubo('cruceta_f', [R_(x, dz * (1 + .3 * abs(x / .122) ** 2)) for x in [-.116 + .232 * i / 24 for i in range(25)]], .0026, 'oro_b', False, 5), wa)
    pesar(tubo('cruceta_v', [R_(x, .0045 * math.sin(x * 130)) for x in [-.106 + .212 * i / 48 for i in range(49)]], .0021, 'oro_b', False, 5), wa)
PU, PO = -.125, -.160  # el puño da para las dos manos
pesar(torno('puno', [(0, PU), (.0150, PU), (.0172, PU + .05), (.0168, 0), (.0158, .050), (0, .052)], 18, 'guante_b', q), wa)
for s in (1, -1): pesar(tubo('cordon', [q @ V((.0172 * math.cos(s * a), .0172 * math.sin(s * a), mezcla(PU, .050, i / 90))) for i, a in enumerate([2 * math.pi * 5 * i / 90 for i in range(91)])], .0016, 'lana_b', False, 4), wa)
for z in (.049, PU): pesar(torno('virola', [(.014, z - .006), (.0205, z - .004), (.0205, z + .004), (.014, z + .006)], 20, 'oro_b', q), wa)
D_ = q @ Matrix.Translation((0, 0, PO)) @ Matrix.Rotation(math.pi / 2, 4, 'X'); r = .0360; pesar(torno('pomo', [(0, -.0095), (r * .78, -.0095), (r * .82, -.0130), (r * .97, -.0130), (r, -.0085), (r, .0085), (r * .97, .0130), (r * .82, .0130), (r * .78, .0095), (0, .0095)], 36, 'oro_b', D_), wa)
for s in (1, -1): cruz(lambda x, y, m=0, s=s: D_ @ V((x, y * -1, s * (.0095 + m))), r * .62, 'oro_b', wa, .0030)

quitar(cuerpo, lambda p: p.z < ZN - .02 and por_brazo(p) < 1.86 or p.z > ZO + .10 or por_brazo(p) > .3 and p.z < ZH + .03 or p.y > CR.y + .01 and p.z > ZN)
quitar(cuerpo, lambda p: p.z > ZO - .125 and p.y < CR.y - .02 and not (abs(p.z - ZO) < .022 and abs(p.x) < .06))  # la cara asomaría por la máscara
quitar(bpy.data.objects['cota'], lambda p: alt(495) < p.z < ZT - .06 and abs(p.x) < .30)  # el muslo que siempre tapa la falda
for v in bpy.data.objects['cota'].data.vertices:  # y el resto, algo más fino, para que no asome al adelantar la pierna
    if v.co.z < alt(490): l = 'l' if v.co.x > 0 else 'r'; e_ = H['calf_' + l].lerp(H['thigh_' + l], (v.co.z - ZR) / (H['thigh_' + l].z - ZR)); e_.z = v.co.z; v.co = v.co.lerp(e_, .16 * paso(alt(585), alt(540), v.co.z))
terminar(('Eyes', 'Eyelashes')); ver_prueba()
