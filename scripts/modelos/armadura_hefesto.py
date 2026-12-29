# Viste a Hefesto según las vistas de Diego: mandil de cuero con tirantes cruzados y faja anudada, pantalón y botas, brazales cosidos, gorro de fragua, melena y barba entrecanas, martillo y tenazas.
from ropero import *
material('cuero_h', 'cuero', (.026, .010, .005), (.112, .041, .018), cuarteado=(.36, .125, .040)); material('cuero_o', 'cuero', (.020, .009, .005), (.074, .030, .015), cuarteado=(.24, .085, .030)); material('cuero_bo', 'cuero', (.040, .018, .009), (.130, .062, .030), cuarteado=(.32, .135, .055)); material('costura', 'tela', (.34, .13, .025), (.60, .27, .065), limpio=True)
material('pano', 'tela', (.018, .016, .015), (.060, .054, .050)); material('oro_h', 'metal', (.50, .25, .050), (.88, .55, .16)); material('forja', 'metal', (.075, .070, .068), (.30, .285, .275)); material('tenaza', 'metal', (.055, .040, .032), (.20, .155, .125))
ACABADO['piel'] = dict(valor=.72, sat=1.18, tinte=(1., .80, .62)); ACABADO['cejas'] = (.55, .45, .36); ACABADO['ojos'] = (.75, .62, .50)
C_, O_, K_ = 'cuero_h', 'oro_h', 'costura'; PX = ZO / 1372; YC = -.045; random.seed(5)  # metros por píxel de las vistas
def zv(y): return (1505 - y) * PX  # altura de un píxel
piel = pesos_cuerpo

# --- radio del torso alisado, con los huecos rellenos: el cuero no se mete entre los músculos
NA, NZ, Z0, Z1 = 144, 40, zv(760), zv(385)
def hueco(a, z): k = arbT.ray_cast(V((0, YC, z)) + cen(a, .6, 0), -cen(a, 1, 0)); return min(.27, .6 - k[3]) if k[0] else .06
TT = [[hueco(2 * math.pi * i / NA, mezcla(Z0, Z1, j / NZ)) for j in range(NZ + 1)] for i in range(NA)]
TT = [[max(TT[(i + k) % NA][j] * math.cos(math.radians(2.5 * k)) for k in range(-5, 6)) for j in range(NZ + 1)] for i in range(NA)]
for _ in range(6): TT = [[(TT[i - 1][j] + TT[(i + 1) % NA][j] + TT[i][max(0, j - 1)] + TT[i][min(NZ, j + 1)] + TT[i][j] * 2) / 6 for j in range(NZ + 1)] for i in range(NA)]
def en_torso(a, z, s=0): x = a / (2 * math.pi) * NA % NA; i = int(x); t = (z - Z0) / (Z1 - Z0); return cen(a, mezcla(tramo(TT[i % NA], t), tramo(TT[(i + 1) % NA], t), x - i) + s, z, YC)

# --- pantalón de paño con arrugas en las rodillas, y sus dos bolsillos
def arruga(c, n):
    k = paso(zv(860), zv(1010), c.z); s = 1 if c.x > 0 else -1; g = math.atan2(c.x - s * .205, -c.y)
    return .003 + k * paso(zv(1262), zv(1200), c.z) * (.009 + .0075 * math.sin(c.z * 105 + 1.6 * math.sin(g * 2 + s) + 2 * s) + .004 * math.sin(c.z * 61 + g * 3))
bm = trozo(lambda c: zv(1330) < c.z < zv(590) and por_brazo(c) < .3, [lambda c: zv(1290) - c.z, lambda c: c.z - zv(630)], .010, 5, arruga); pesar(objeto('pantalon', bm, 'pano'), piel); PA = superficie('pantalon')[0]
for s in (1, -1):
    b = [(48, 700), (138, 694), (138, 775), (93, 800), (48, 780), (48, 700)]; pesar(tubo('bolsillo', [ante(PA, s * tramo([p[0] for p in b], i / 40) * PX, zv(tramo([p[1] for p in b], i / 40)), .0015, 1) for i in range(41)], .0026, K_, False, 4), piel)

# --- mandil: peto que se abre hacia los costados y falda abierta por detrás
AP = [(399, 36), (450, 38), (500, 46), (540, 62), (580, 92), (625, 120)]  # semiángulo a cada altura
def medio(y): i = max(0, min(4, next((k - 1 for k in range(1, 6) if y <= AP[k][0]), 4))); return math.radians(mezcla(AP[i][1], AP[i + 1][1], paso(AP[i][0], AP[i + 1][0], y) * .4 + .6 * max(0, min(1, (y - AP[i][0]) / (AP[i + 1][0] - AP[i][0])))))
def peto(u, v, s=0):
    w = 2 * u - 1; y = mezcla(399, 625, v); a = w * medio(y); return en_torso(a, zv(y), .013 + s + .006 * paso(.45, 1, v) * math.sin(y * .13 + 2.2 * math.sin(2 * a + 1)) * (1 - w ** 4))
def falda(u, v, s=0):
    a = math.radians(mezcla(-122, 122, u)); y = mezcla(632, 1085, v); r0 = en_torso(a, zv(640)); r0 = math.hypot(r0.x, r0.y - YC) + .016
    r1 = 1 / math.hypot(math.sin(a) / .264, math.cos(a) / .205); k = [h_[3] for q in (zv(y), zv(y) + .03, zv(y) - .03) if (h_ := PA.ray_cast(V((0, YC, q)) + cen(a, .6, 0), -cen(a, 1, 0)))[0]]; r = max(mezcla(r0, r1, v ** .6), .6 - min(k) + .016 if k and min(k) < .55 else 0)
    n = math.hypot((a + .70) * .9, v + .06); pl = .021 * math.sin(math.atan2(a + .80, v + .06) * 11 + 1.5 * v) * paso(.02, .30, n) * (1 - .55 * v) + .008 * v * math.sin(5 * a + 1)  # los pliegues salen del nudo
    return cen(a, r + pl + s + .034 * paso(.9, 1.6, abs(a)) * paso(0, .10, v), zv(y) + .006 * math.sin(4 * a) * v, YC)  # más holgada por detrás, donde empuja la pierna retrasada
for n, f, nu, nv, w in (('peto', peto, 44, 30, rigido), ('mandil', falda, 84, 30, tronco)):
    o = rejilla(n, f, nu, nv, C_); grosor(o, .005); pesar(o, w)
def canto(f, r, mat, w, m=.0, s=.003, arriba=True):
    l = [f(m, mezcla(m if arriba else 0, 1 - m, i / 24), s) for i in range(25)] + [f(mezcla(m, 1 - m, i / 60), 1 - m, s) for i in range(1, 61)] + [f(1 - m, mezcla(1 - m, m if arriba else 0, i / 24), s) for i in range(1, 25)]; pesar(tubo('canto', l, r, mat, False, 5), w)
canto(peto, .0055, C_, rigido); canto(falda, .0055, C_, tronco); canto(falda, .0017, K_, tronco, .035, .006, False)
vira = lambda u, v: peto(mezcla(-.02, 1.02, u), mezcla(-.012, .205, v), .009)  # vuelta doblada del peto, con dos remaches
o = rejilla('vira', vira, 30, 5, C_); grosor(o, .004); pesar(o, rigido)
for v in (0, 1): pesar(tubo('vira_r', [vira(i / 30, v) for i in range(31)], .0045, C_, False, 5), rigido); pesar(tubo('vira_k', [vira(i / 30, .16 + .68 * v) + V((0, -.0050, 0)) for i in range(1, 30)], .0014, K_, False, 4), rigido)
def remache(p, d, r=.0125, w=rigido): pesar(torno('remache', [(0, .55 * r), (.5 * r, .48 * r), (.85 * r, .28 * r), (r, 0), (r, -.3 * r)], 14, O_, mira(p, d)), w)
for u in (.15, .85): p = vira(u, .5); remache(p + V((0, -.004, 0)), V((p.x * .6, -1, .1)))

# --- tirantes: suben de las argollas, pasan por el hombro y se cruzan en la espalda
def tirante(s):
    l = [ante(arbol, s * mezcla(.127, .122, i / 8), mezcla(zv(352), zv(262), i / 8), .010) for i in range(9)]
    l += [V((s * mezcla(.122, .110, i / 6), y := mezcla(l[8].y + .03, .045, i / 6), caer(s * mezcla(.122, .110, i / 6), y, .010))) for i in range(7)]
    l += [ante(arbol, s * mezcla(.104, -.138, i / 16), mezcla(zv(300), zv(596), i / 16), .010 + .004 * (s > 0) * math.exp(-((i - 7) / 3) ** 2), 1) for i in range(17)]
    P = [tramo(l, i / 70) for i in range(71)]
    for _ in range(30):
        P = [P[0], *suave(P, 1)[1:-1], P[-1]]
        for i in range(1, 70): c, n = arbol.find_nearest(P[i])[:2]; k = (P[i] - c).dot(n); P[i] = P[i] + n * (.010 - k) * (1 if k < .010 else .3 * (k > .016))
    N = [arbol.find_nearest(p)[1] for p in P]; N = suave(N, 12); F = []
    for i in range(71): t = (P[min(70, i + 1)] - P[max(0, i - 1)]).normalized(); F.append((P[i], t.cross(N[i]).normalized(), N[i].normalized()))
    def f(u, v): p, la, n = F[round(v * 70)]; w = 2 * u - 1; q = p + la * w * .0235; c, m = arbol.find_nearest(q)[:2]; return q + m * max(0, .007 - (q - c).dot(m))
    o = rejilla('tirante', f, 4, 70, 'cuero_o'); grosor(o, .005); pesar(o, piel)
    for u in (0, 1): pesar(tubo('tirante_r', [f(u, i / 70) + F[i][2] * .004 for i in range(71)], .0036, C_, False, 4), piel)
    p, la, n = F[3]; remache(p + n * .005, n, .0085, piel); p, la, n = F[68]; remache(p + n * .005, n, .012, rigido)
    a = l[0] + V((0, -.004, -.030)); q = mira(a, V((s * .30, -1, .25))); R = .036; pesar(tubo('argolla', [q @ V((R * math.cos(k), R * math.sin(k), .004)) for k in [2 * math.pi * i / 28 for i in range(28)]], .0068, O_, True, 8), rigido)
    def trabilla(u, v): w = 2 * u - 1; p = tramo([V(k) for k in ((-R + .013, .004), (-R + .002, .014), (-R - .012, .012), (-R - .030, .006), (-R - .045, .004))], v); return a + V((s * .004 + w * .019, 0, 0)) + V((0, -p[1] - .004, p[0]))
    o = rejilla('trabilla', trabilla, 2, 8, 'cuero_o'); grosor(o, .006); pesar(o, rigido)
for s in (1, -1): tirante(s)

# --- faja enrollada, con el nudo a su derecha y dos cabos que cuelgan
def faja(u, v):
    a = 2 * math.pi * u; y = mezcla(592, 668, v) + 5 * math.sin(a + .6); p = abs(math.cos(math.pi * (3.5 * v + .5 * math.sin(a + .8) + .12 * math.sin(3 * a)))); return cen(a, math.hypot(*(en_torso(a, zv(max(600, min(650, y)))) - V((0, YC, 0))).xy) + .018 + .019 * math.sin(math.pi * min(1, max(0, v))) ** .6 + .016 * p * math.sin(math.pi * v) ** .7, zv(y), YC)
pesar(rejilla('faja', faja, 110, 22, C_, True), tronco)
AN = math.radians(-46); kn = faja(AN / (2 * math.pi) % 1, .5); fu = cen(AN, 1, 0); la = V((-fu.y, fu.x, 0))
for d, e, g in ((V((0, 0, .004)), (.034, .027, .036), 0), (la * .030 + V((0, 0, .012)), (.030, .020, .021), .5), (-la * .030 + V((0, 0, -.006)), (.030, .020, .020), -.4)):
    q = Matrix.Translation(kn + fu * .016 + d) @ Matrix((la, fu, V((0, 0, 1)))).transposed().to_4x4() @ Matrix.Rotation(g, 4, 'Y')
    pesar(rejilla('nudo', lambda u, v, e=e, q=q: q @ V((e[0] * math.sin(math.pi * v) * math.cos(2 * math.pi * u), e[1] * math.sin(math.pi * v) * math.sin(2 * math.pi * u), e[2] * math.cos(math.pi * v))) * 1, 14, 8, C_, True), tronco)
SF = superficie('mandil', 'faja')
for x0, x1, y1, an, sp in ((.004, -.032, 985, .030, .010), (.012, .030, 925, .027, .020)):
    def cabo(u, v, x0=x0, x1=x1, y1=y1, an=an, sp=sp):
        z = mezcla(kn.z - .010, zv(y1), v); w = 2 * u - 1; b = kn + la * (mezcla(x0, x1, v ** .8) + w * an * mezcla(.45, 1, paso(0, .3, v))); r = max([.6 - k[3] for t in SF if (k := t.ray_cast(V((0, YC, z)) + fu * .6 + la * (b - kn).dot(la), -fu))[0]] or [.2])
        return V((0, YC, z)) + fu * (max(r + .006, math.hypot(kn.x, kn.y - YC) + .016 - .10 * v) + sp * .5 + .005 * math.cos(3 * w + 4 * v)) + la * (b - kn).dot(la)
    o = rejilla('cabo', cabo, 6, 22, C_); grosor(o, .005); pesar(o, tronco); pesar(tubo('cabo_k', [cabo(.10, i / 22) + fu * .006 for i in range(4, 22)] + [cabo(.1 + .8 * i / 6, .965) + fu * .006 for i in range(7)] + [cabo(.90, i / 22) + fu * .006 for i in range(21, 3, -1)], .0014, K_, False, 4), tronco)

# --- brazales de cuero cosidos con aspas
def aspa(p, n, t, r, w, g=.0030):
    b = n.cross(t).normalized()
    for k in (1, -1): pesar(tubo('aspa', [p + (t * e + b * e * k) * r + n * (.0025 + .004 * (1 - e * e)) for e in (-1, -.5, 0, .5, 1)], g, K_, False, 5), w)
for l, s in (('l', 1), ('r', -1)):
    aro('brazal', l, 'lowerarm', 'hand', .34, .97, .012, C_); BR = superficie('brazal_' + l)[0]; w = lambda p, l=l: {'lowerarm_' + l: 1}
    h, m = H['lowerarm_' + l], H['hand_' + l]; d = (m - h).normalized(); L = (m - h).length; fr = V((s * .35, -.8, .45)); fr = (fr - d * fr.dot(d)).normalized(); ot = d.cross(fr)
    def pega(t, g=0): a = h + d * L * t; r = fr * math.cos(g) + ot * math.sin(g); k = BR.ray_cast(a + r * .2, -r); return k[0] or a + r * .05, r
    for t0 in (.355, .425, .885, .955): pesar(tubo('brazal_r', [pega(t0, 2 * math.pi * i / 28)[0] for i in range(28)], .0062 if t0 in (.355, .955) else .0034, C_, True, 6), w)
    for t in (.52, .65, .78): p, n = pega(t); aspa(p, n, d, .0125, w)
    pesar(tubo('raja', [pega(mezcla(.44, .87, i / 10))[0] + pega(.6)[1] * .0015 for i in range(11)], .0022, 'cuero_o', False, 4), w)

# --- botas de caña ancha con arrugas en el tobillo, dobladillo y suela
for l, s in (('l', 1), ('r', -1)):
    k, t = H['calf_' + l], H['foot_' + l]; pc = lambda p, l=l, t=t: {'calf_' + l: paso(t.z - .015, t.z + .055, p.z), 'foot_' + l: 1 - paso(t.z - .015, t.z + .055, p.z)}
    def cana(u, v):
        z = mezcla(zv(1266), .060, v); a = 2 * math.pi * u; c = k.lerp(t, max(0, min(1, (k.z - z) / (k.z - t.z)))) + V((0, .012 * paso(.6, 1, v), 0)); e = V((math.sin(a), -math.cos(a), 0)); h_ = arbol.ray_cast(V((c.x, c.y, max(z, .095))), e)
        r = min(.094, h_[3] if h_[0] else .05); pa = PA.ray_cast(V((c.x, c.y, z)) + e * .2, -e) if v < .3 else (None,); r = max(r, .2 - pa[3] - .006) if pa[0] else r; base_ = mezcla(.086, .066, paso(.05, .70, v)); return V((c.x, c.y, z)) + e * (max(r + .013, base_) + .0045 * paso(.35, .6, v) * (1 - paso(.88, 1, v)) * math.sin(v * 46 + 2 * math.sin(a + s)))
    pesar(rejilla('cana_' + l, cana, 30, 26, 'cuero_bo', True), pc); pesar(tubo('cana_r', [cana(i / 30, 0) for i in range(30)], .0065, 'cuero_bo', True, 6), pc); pesar(tubo('cana_k', [cana(i / 30, .055) + (cana(i / 30, .055) - V((k.x, k.y, cana(0, .055).z))).normalized() * .001 for i in range(30)], .0016, K_, True, 4), pc)
    pesar(tubo('cana_c', [cana(.25 if s > 0 else .75, i / 20) for i in range(18)], .0028, 'cuero_bo', False, 5), pc)
    escarpe(l, 'cuero_bo', 0); pie = [v.co for v in base.vertices if v.co.x * s > 0 and v.co.z < .13]; o = bpy.data.objects['escarpe_' + l]
    for v in o.data.vertices: c = V((t.x + s * .010, v.co.y, .05)); v.co.x = c.x + (v.co.x - c.x) * 1.10; v.co.z = .014 + v.co.z * (1.06 if v.co.y > -.16 else 1.16)
    planta = [v.co for v in o.data.vertices if v.co.z < .06]; ys = (min(p.y for p in planta), max(p.y for p in planta))
    def suela(u, v):  # contorno de la bota, algo más ancho, con tacón
        a = 2 * math.pi * u; y = (ys[0] + ys[1]) / 2 - math.cos(a) * ((ys[1] - ys[0]) / 2 + .004); f = [p.x for p in planta if abs(p.y - y) < .014] or [t.x]; m_, w_ = (min(f) + max(f)) / 2, (max(f) - min(f)) / 2; x = m_ + math.copysign(min(w_ + .007, .2), math.sin(a)) * min(1, abs(math.sin(a)) * 2.2) ** .6
        return V(((m_, x, x, m_)[round(v * 3)], (y if 0 < v < 1 else y), (.030, .030, .000 if y > -.02 or y < -.075 else .007, .000 if y > -.02 or y < -.075 else .007)[round(v * 3)]))
    pesar(rejilla('suela_' + l, suela, 44, 3, 'cuero_o', True), lambda p, l=l, b=H['ball_' + l]: {'ball_' + l: 1 - paso(b.y - .02, b.y + .03, p.y), 'foot_' + l: paso(b.y - .02, b.y + .03, p.y)})

# --- gorro de cuero blando: se vence hacia atrás y a su derecha
SP = .026; TIP = V((-.50, .82, .20)).normalized()
borde_g = lambda a: mezcla(zv(103), zv(131), (1 - math.cos(a)) / 2 * .85 + .15 * math.sin(a) ** 2)
def gorro(u, v, s=0):
    a = 2 * math.pi * u; z0 = borde_g(a); e0 = math.asin(max(-1, min(1, (z0 - CR.z) / (CZ + SP)))); e = mezcla(e0, math.pi / 2, v)
    d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); r_ = 1 if e > 0 else 1 / max(.5, math.cos(e))
    p = CR + V((d.x * (CX + SP) * r_, d.y * (CY + SP) * r_, d.z * (CZ + SP))); g = math.acos(max(-1, min(1, d.dot(TIP)))); w = math.exp(-(g / .85) ** 2) * paso(0, .30, v)
    f = math.atan2(d.z - TIP.z, d.x - TIP.x); return p + V((0, 0, .012)) * paso(.05, .5, v) * (1 - w) + V((-.044, .078, -.022)) * w + V((-.016, .006, -.066)) * w ** 2 + d * (s + .010 * paso(.03, .3, v) * (1 - paso(.80, 1, v)) + .015 * (abs(math.sin(2.5 * f + 2 * g)) - .5) * paso(.2, .6, g) * (1 - paso(1.1, 1.7, g)) * paso(.05, .30, v))
o = rejilla('gorro', gorro, 72, 30, C_, True); pesar(o, cabeza)
def cenefa(u, v): p, q = gorro(u, 0), gorro(u, .10); e = V((p.x, p.y - CR.y, 0)).normalized(); return p + (q - p).normalized() * .030 * (v - .15) + e * (.0035 + .0050 * math.sin(math.pi * v) ** .5)
o = rejilla('cenefa', cenefa, 72, 6, C_, True); pesar(o, cabeza); pesar(tubo('cenefa_k', [cenefa(i / 72, .80) for i in range(72)], .0014, K_, True, 4), cabeza)
for u in (0, .5):
  lomo = [gorro(u, .10 + .80 * i / 24) for i in range(25)]; pesar(tubo('raja_g', [p + (p - CR).normalized() * .002 for p in lomo], .0034, 'cuero_o', False, 5), cabeza)
  for i in (3, 9, 15, 21): p = lomo[i]; aspa(p, (p - CR).normalized(), (lomo[i + 1] - lomo[i - 1]).normalized(), .0125, cabeza, .0036)

# --- melena entrecana que asoma del gorro y barba cerrada
CANO = (.27, .175, .100)
for capa_, n, r in ((0, 32, .0140), (1, 32, .0125), (2, 28, .0105)):
    for i in range(n):
        A = mezcla(68, 292, (i + .5 * (capa_ % 2)) / (n - 1 + .5 * (capa_ % 2))) + random.uniform(-4, 4); g = math.radians(A); de = V((math.sin(g), -math.cos(g), 0)); atras = paso(110, 180, 180 - abs(180 - A)); fase = random.uniform(0, 6.28); vu = random.uniform(.8, 1.3)
        z0 = borde_g(g) + .012; z1 = zv(mezcla(225, 246, atras) - 26 * capa_ + random.uniform(-12, 10)); ab = .006 + .009 * capa_; l = []; ot = V((math.cos(g), math.sin(g), 0))
        for k in range(17):
            t = k / 16; sale = ab + .040 * math.sin(math.pi * min(1, t * .80)) + .020 * vu * paso(.72, 1, t) + .008 * vu * math.sin(fase + 9 * t) * paso(.1, .4, t)
            l.append(fuera_de(V((de.x * (CX + sale), CR.y + de.y * (CY + sale), mezcla(z0, z1, t))) + ot * .018 * vu * math.sin(fase + 8 * t) * paso(.05, .5, t), .008 + .004 * capa_))
        mechon('melena', l, r, cuello_, CANO, .5)
barba_ondas(CANO, .034, .020, .032, .072, .0130, .5)

# --- martillo de forja, a su derecha, y tenazas a su izquierda
q = agarre('r'); m = lambda p: {'hand_r': 1}
def puno(u, v): z = mezcla(-.165, .160, v); a = 2 * math.pi * u; k = (v * 9 + u) % 1; r = .0180 + .0030 * min(1, k * 4) * (1 - .35 * k); return q @ V((r * math.cos(a), r * math.sin(a), z))
pesar(rejilla('mango', puno, 14, 63, 'cuero_o', True), m)
for z0, z1, r in ((-.205, -.155, .0245), (.150, .182, .0265)): tallo(q, 'virola', [(0, z0), (r * .86, z0), (r, z0 + .006), (r, z1 - .006), (r * .86, z1), (0, z1)], O_, 'r', 18)
bloque('martillo', 'forja', q @ Matrix.Translation((0, 0, .246)), (.240, .125, .138), m, .021, 1)
q = agarre('l'); mi = lambda p: {'hand_l': 1}
for s in (1, -1):
    P = suave([V(p) for p in ((-.026, -.190), (-.022, -.120), (-.015, -.03), (-.015, .06), (-.022, .14), (-.024, .185), (-.010, .222), (.008, .250), (.034, .278), (.050, .305), (.046, .334), (.028, .360), (.014, .374))], 1)
    P = [V((s * (tramo([p.x for p in P], i / 30)), 0, tramo([p.y for p in P], i / 30))) for i in range(31)]; R = [tramo([.0090, .0095, .0095, .0100, .0115, .0135, .0165, .0165, .0165, .0175, .0140, .0095, .0040], i / 30) for i in range(31)]
    o = tubo('tenaza', [q @ (p + V((0, s * .009 * paso(.16, .20, p.z) * (1 - paso(.25, .29, p.z)), 0))) for p in P], .01, 'tenaza', False, 6, R); pesar(o, mi)
pesar(torno('pasador', [(0, .027), (.010, .026), (.015, .021), (.015, -.021), (.010, -.026), (0, -.027)], 16, O_, q @ Matrix.Translation((0, 0, .236)) @ Matrix.Rotation(math.pi / 2, 4, 'X')), mi)

quitar(cuerpo, lambda p: p.z < zv(640) and por_brazo(p) < .5 or p.y < -.06 and zv(640) < p.z < zv(440) and abs(p.x) < .10 or p.z > ZO + .075)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
