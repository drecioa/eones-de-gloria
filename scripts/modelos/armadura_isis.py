# Viste a Isis: túnica blanca cruzada, collar usej y cinturón de lapislázuli, manto de plumas, melena ondulada, tocado de buitre con cuernos y disco solar, y vara rematada en anj.
from ropero import *
material('lino_c', 'tela', (.46, .43, .38), (.80, .77, .70)); material('oro_c', 'metal', (.60, .34, .08), (.88, .60, .19)); material('lapis', 'laca', (.006, .022, .13), (.016, .070, .36))
material('gema', 'laca', (.006, .030, .26), (.020, .13, .75)); material('sol', 'laca', (.62, .10, .008), (.95, .30, .030)); material('pluma_a', 'tela', (.006, .024, .13), (.020, .080, .36)); material('pluma_o', 'tela', (.42, .22, .040), (.74, .46, .12))
ACABADO['piel'] = dict(valor=.84, sat=1.18, tinte=(1., .87, .73)); O_ = 'oro_c'

# --- túnica cruzada, cinturón de lapislázuli con hebilla y paño central
usej((O_, 'lapis', 'lapis', O_, 'lapis', 'lapis', O_, 'lapis', O_), O_, 'lapis', (), .019)  # sobre la piel, con sitio para que la tela pase por debajo
ZV, PZ, Z0, Z1, NA, NZ = ZH - .245, PEZON[0].z, ZT - .015, ZH - .045, 168, 56  # vértice del escote, pecho y límites del corpiño
def escote(c): return min(.026 + .42 * (c.z - PZ), .088) * paso(ZV, PZ - .02, c.z) - abs(c.x) if c.y < .02 and c.z > ZV else -.01  # en pico, del collar al talle
RC = [[radio(2 * math.pi * i / NA, mezcla(Z0, Z1, j / NZ), 0, arbT) for j in range(NZ + 1)] for i in range(NA)]
for _ in range(7): RC = [[(RC[i - 1][j] + RC[(i + 1) % NA][j] + RC[i][max(0, j - 1)] + RC[i][min(NZ, j + 1)] + RC[i][j] * 2) / 6 for j in range(NZ + 1)] for i in range(NA)]  # la tela sigue el cuerpo sin marcar el detalle
def pano_(u, v): i, j = round(u * NA) % NA, round(v * NZ); a = 2 * math.pi * i / NA; z = mezcla(Z0, Z1, v); k = paso(ZH - .15, ZH - .10, z); p = cen(a, RC[i][j] + mezcla(.014, .005, k), z); return p + cen(a, 1, 0) * cruzado(p, None) * 1.25 * (1 - k)
corpino = rejilla('corpino', pano_, NA, NZ, 'lino_c', True)
bm = bmesh.new(); bm.from_mesh(corpino.data)
for f in (escote, lambda c: abs(c.x) - mezcla(.185, .120, paso(ZH - .16, ZH - .06, c.z)) if c.z > ZH - .16 else -.01): cortar(bm, f)
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.001); lz = bordes(bm); bm.normal_update()
if sum(c.normal.dot(V((c.calc_center_median().x, c.calc_center_median().y, 0))) for c in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])  # del revés, el horneado la ensucia
bm.to_mesh(corpino.data); bm.free(); pesar(corpino, pesos_cuerpo)
for l in lz: pesar(tubo('ribete', l, .0052, O_), pesos_cuerpo)
apoyo = [arbol, *superficie('corpino')]
for s in (1, -1):  # tirantes fruncidos que suben desde el escote y se pierden bajo el collar
    P = [[min((ante(t, s * mezcla(mezcla(.054, .066, v), mezcla(.150, .118, v), u), mezcla(ZH - .066, ZH + .030, v), .010 + .0035 * abs(math.sin(u * 4 * math.pi))) for t in apoyo[:1 + (v < .25)]), key=lambda p: p.y) for v in [j / 14 for j in range(15)]] for u in [i / 24 for i in range(25)]]
    for _ in range(3): P = [[(f_[max(0, j - 1)] + f_[j] * 2 + f_[min(14, j + 1)]) / 4 if 0 < j < 14 else f_[j] for j in range(15)] for f_ in P]
    o = rejilla('tirante', lambda u, v: P[round(u * 24)][round(v * 14)], 24, 14, 'lino_c'); grosor(o, .003); pesar(o, pesos_cuerpo)
    for f_ in (P[0], P[-1]): pesar(tubo('tirante_r', [p + V((0, -.002, 0)) for p in f_], .0052, O_, False), pesos_cuerpo)
sup = superficie('corpino')[0]; pesar(tubo('cruce', [ante(sup, .115 * (1 - (1 - t) ** 1.4), mezcla(ZV - .002, ZT + .046, t), .006) for t in [i / 14 for i in range(15)]], .0052, O_, False), pesos_cuerpo)  # el borde de un paño monta sobre el otro
falda = faldon('vestido', 'lino_c', ZT + .01, .050, .160, 27, .017, .012); pesar(tubo('bajo', [falda(i / 150, 1) for i in range(150)], .008, O_), tronco)
banda('cinto', 'lapis', ZT + .044, ZT - .040, .026, .006, ribete=O_)
for g in range(-150, 180, 30):  # tramos de oro que parten el esmalte
    if abs(g) > 10: a = math.radians(g); pesar(tubo('tramo', [cen(a, talle(a, z) + .034, z) for z in (ZT + .042, ZT + .002, ZT - .038)], .0045, O_, False), tronco)
colgante('pano', 'lapis', 0, 8.5, ZT - .03, ZR - .20, 1, .034, O_, .140); colgante('pano_o', O_, 0, 3, ZT - .05, ZR - .17, 1, .041, None, .140)
hz = cen(0, talle(0, ZT) + .040, ZT + .002); esfera('hebilla', hz, .050, O_, tronco, (.86, .30, 1.10)); esfera('hebilla_g', hz + V((0, -.009, 0)), .036, 'gema', tronco, (.80, .42, 1.12))

# --- joyas
kohl()
col = superficie('usej')[0]; broche = ante(col, 0, min(z for z in [ZH - .15 + .004 * i for i in range(60)] if col.ray_cast(V((0, -.7, z)), V((0, 1, 0)))[0]) + .030, .006); esfera('broche', broche, .027, O_, rigido, (.90, .42, 1.15)); esfera('broche_g', broche + V((0, -.006, 0)), .019, 'gema', rigido, (.86, .50, 1.18))
for l in 'lr':
    aro('brazalete', l, 'upperarm', 'lowerarm', .46, .62, .008, 'lapis', O_); aro('muneca', l, 'lowerarm', 'hand', .58, .94, .010, 'lapis', O_, .004); aro('muneca_c', l, 'lowerarm', 'hand', .72, .80, .015, O_); sandalia(l, O_)

def pluma(nombre, eje, lado, L, ancho, mat, peso, punta=O_):
    """Pluma de punta redonda con el filo de oro: eje(t) da la línea central, y lado, hacia dónde se ensancha."""
    def f(u, v):
        u = (0, .07, .28, .5, .72, .93, 1)[round(u * 6)]; v = 1 - (1 - v) ** 1.7; w = max(0, (v - 1) * L / ancho + 1)  # la punta es medio círculo
        return eje(v) + lado * (2 * u - 1) * ancho * (.55 + .45 * min(1, v * 3)) * math.sqrt(max(.004, 1 - w * w)) - V((0, 0, .004)) * abs(2 * u - 1)
    o = rejilla(nombre, f, 6, 9, mat); o.data.materials.append(sastre.MATS[punta])
    for i, p in enumerate(o.data.polygons):
        if i // 9 in (0, 5) or i % 9 > 5: p.material_index = 1
    pesar(o, peso)

# --- manto de plumas prendido bajo el collar: la capa hace de forro y mueve las plumas
capa([arbol, *superficie('corpino', 'usej')], lambda a: talle(a, ZC) + .02, ZH - 1.53, 1.0, .015, 'pluma_a', 7)  # siete filas de huesos, para que en «Alas protectoras» se abra en dos alas
forro = bpy.data.objects['capa']; malla = [v.co.copy() for v in forro.data.vertices]; NOM = [g.name for g in forro.vertex_groups]; PES = [{NOM[g.group]: g.weight for g in v.groups} for v in forro.data.vertices]
def tela(u, v):
    x = max(0, min(90, u * 90)); y = max(0, min(33.999, v * 34)); i, j = min(89, int(x)), int(y); q = lambda a, b: malla[a * 35 + b]
    return q(i, j).lerp(q(i + 1, j), x - i).lerp(q(i, j + 1).lerp(q(i + 1, j + 1), x - i), y - j)
def lisa(u, v):  # la tela sin sus pliegues, para que las filas no se claven unas en otras
    ps = [tela(min(1, max(0, u + d)), v) for d in (-.10, -.075, -.05, -.025, 0, .025, .05, .075, .10)]; p = tela(u, v); p.y = max(p.y, sum(q.y for q in ps) / 9 + .012); return p
FILAS = [(.60, .44, 19, 'pluma_a'), (.40, .38, 17, 'pluma_a'), (.22, .32, 15, 'pluma_a'), (.07, .27, 13, 'pluma_a'), (-.01, .15, 13, 'pluma_o')]
for k, (v0, L, n, mat) in enumerate(FILAS):
    ancho = 2.0 * (v0 + L) * 1.11 / n  # lo justo para que sigan solapadas con la capa abierta en dos alas; plegadas, cada una asoma bajo la de al lado
    for i in range(n):
        u0 = .07 + .86 * (i + .5) / n; s = 1 if u0 > .5 else -1; abre = (u0 - .5) * .10
        def eje(t, u0=u0, v0=v0, L=L, abre=abre, k=k):
            v = v0 + L * t; p = lisa(u0 + abre * t * .6, min(1, max(0, v))); return p + V((abre * .4 * t, .010 + .014 * k + .010 * t, -max(0, v - 1) * 1.05 - (.05 * abs(2 * u0 - 1) ** 2 * t if not k else 0)))
        lat = lisa(min(1, u0 + .08), v0 + .1) - lisa(max(0, u0 - .08), v0 + .1); lat.z = 0; lat.normalize(); lat.y -= s * .13
        guia = [(eje(t / 12).z, v0 + L * t / 12) for t in range(13)]; x_ = 6 * i / (n - 1); c = min(5, int(x_))
        def con_su_cana(p, g=guia, x_=x_, c=c):  # cada pluma gira entera: si no, al abrirse la capa se estiraría como un paraguas
            v = max(0, min(1, min(g, key=lambda q: abs(q[0] - p.z))[1])); alto = {}
            for h, w in PES[45 * 35 + round(v * 34)].items(): f = h.split('_')[1] if h.startswith('capa') else ''; alto[f] = alto.get(f, 0) + w
            return {(f'capa{c + 1 + k}_{f}' if f else 'spine_03'): w * q + (0 if f or not k else alto[''] * (1 - q)) for k, q in ((0, 1 - x_ + c), (1, x_ - c)) for f, w in alto.items()}
        pluma(f'pluma{k}_{i}', eje, lat, L, ancho, mat, con_su_cana)

# --- melena negra ondulada: casquete sobre el cráneo y mechones largos por delante y por detrás
ZP = ZH - .015; w_pelo = lambda p: {'head': (k := .30 + .70 * paso(ZN - .02, ZO - .05, p.z)), 'spine_03': 1 - k}
ACABADO['cejas'] = (.02, .015, .012); melena_lisa((.016, .012, .012), ZH + .065, .016, .0045, .010, (.92, 1.18), (.060, .010), w_pelo, .02)
sastre.ACABADO['mats']['pelo_x'].update(oscuro=(.004, .003, .003), claro=(.050, .036, .030), rugosidad=.50)
MEL = superficie('melena')[0]; cae_ = superficie('usej', 'corpino', 'melena'); A0, NU, NV, ZA = .96, 300, 46, ZO + .035
def fin_(a):  # hasta dónde baja: larga por delante y por detrás, y recogida sobre los hombros
    d = abs((a + math.pi) % (2 * math.pi) - math.pi); return mezcla(mezcla(ZH - .130, ZH + .035, paso(1.08, 1.38, d)), ZH - .110, paso(1.78, 2.15, d))
AN = [mezcla(A0, 2 * math.pi - A0, i / NU) for i in range(NU + 1)]; M_ = 70; RH = []
for i in range(M_ + 1):  # apoyo de cada columna: lo que más sobresalga, sin volver a meterse
    a = mezcla(A0, 2 * math.pi - A0, i / M_); d = V((math.sin(a), -math.cos(a), 0)); l = []
    for k in range(NV + 1):
        z = mezcla(ZA, fin_(a), k / NV); c = V((0, CR.y, z)); x = max((h[3] and .5 - h[3] or 0) for h in (t.ray_cast(c + d * .5, -d) for t in (cae_ if z < ZH + .10 else [MEL]))); l.append(max(x + .004, l[-1] - .0015 if l else 0))
    RH.append(l)
for _ in range(6): RH = [[max(RH[i][k] - .002, (RH[max(0, i - 1)][k] + RH[min(M_, i + 1)][k] + RH[i][max(0, k - 1)] + RH[i][min(NV, k + 1)] + RH[i][k] * 2) / 6) for k in range(NV + 1)] for i in range(M_ + 1)]
def melena_(capa_, largo_):
    """Manto de pelo ondulado: guedejas que serpentean, cada una con sus hebras, y acaban en puntas desiguales."""
    ng = 30 - 5 * capa_
    def f(u, v):
        i, k = round(u * NU), round(v * NV); a = AN[i]; g = u * ng + capa_ * .5; n = int(g); x = g - n; s = k / NV  # guedeja y sitio dentro de ella
        punta = largo_ * (.80 + .20 * math.sin(n * 2.4 + 1) ** 2); s2 = s * punta * (1 - .16 * abs(2 * x - 1) ** 1.5 * paso(.6, 1, s))
        kk = min(NV - .001, s2 * NV); m = u * M_; i0 = min(M_ - 1, int(m)); r0 = lambda q: mezcla(RH[q][int(kk)], RH[q][int(kk) + 1], kk - int(kk)); r = mezcla(r0(i0), r0(i0 + 1), m - i0)
        z = mezcla(ZA, fin_(a), s2); fase = (z - ZA) * 38 + math.sin(n * 1.7) * .9 + a * 1.5; onda = paso(.08, .45, s)
        b = a + (.0085 * math.sin(fase) * onda + (.5 - x) * (2 * math.pi / ng) * r * .55 * paso(.72, 1, s)) / max(.08, r)  # serpentea y se afila al final
        r += .003 + .007 * capa_ + (.0075 + .004 * onda) * math.sin(math.pi * x) ** .7 + .0055 * math.cos(fase) * onda + .0013 * math.sin(x * 2 * math.pi * 4 + n) - .010 * (1 - paso(0, .12, s))
        return V((r * math.sin(b), CR.y - r * math.cos(b), z))
    o = rejilla('guedejas', f, NU, NV, 'pelo_x'); pesar(o, w_pelo)
melena_(0, 1); melena_(1, .84)

# --- tocado: casquete de oro, alas de buitre que caen por los lados, diadema con gema, cuernos y disco
def sobre_pelo(a, z, sep):
    d = V((math.sin(a), -math.cos(a), 0)); c = V((0, CR.y, z)); e = V((0, CR.y, max(z, ZH + .11))); h = MEL.ray_cast(e + d * .4, -d); return c + d * (((h[0] - e).length if h[0] else .09) + sep)
toca = concha('toca', O_, lambda g: ZO + .074, .024, .0)
for s in (1, -1):
    for k, (z0, L, n, mat, an) in enumerate(((.050, .215, 6, 'pluma_a', .021), (.064, .150, 6, 'pluma_a', .019), (.078, .085, 7, 'pluma_o', .016))):
        for i in range(n):
            t0 = i / (n - 1); a0 = 1.08 + .80 * t0; d = V((math.sin(a0) * s, -math.cos(a0), 0)); z = lambda t: ZO + z0 - .012 * t0 - L * (1 - .18 * t0) * t
            l = [(sobre_pelo(s * a0, z(j / 12), 0) - V((0, CR.y, z(j / 12)))).length for j in range(13)]
            for j in range(1, 13): l[j] = min(l[j - 1] + .003, max(l[j], l[j - 1] - .001))
            def eje(t, d=d, z=z, l=l, k=k): j = min(11, int(t * 12)); return V((0, CR.y, z(t))) + d * (mezcla(l[j], l[j + 1], t * 12 - j) + .012 + .005 * k + .014 * t)
            pluma(f'ala{s}{k}{i}', eje, V((math.cos(a0) * s, math.sin(a0), 0)).normalized(), L, an, mat, w_pelo)
z0 = ZO + .070; 
def aro_d(a, z, sep):  # ciñe el casquete y el pelo, lo que más sobresalga
    e = V(((CX + .026) * math.sin(a), CR.y - (CY + .026) * math.cos(a), z)); p = sobre_pelo(a, z, .002); c = V((0, CR.y, z)); r = max((e - c).length, (p - c).length) + sep; return c + V((math.sin(a), -math.cos(a), 0)) * r
o = rejilla('diadema', lambda u, v: aro_d(2 * math.pi * u, z0 - .013 + .026 * v, .002), 48, 2, 'lapis', True); grosor(o, .004); pesar(o, cabeza)
for z in (-.013, .013): pesar(tubo('diadema_r', [aro_d(2 * math.pi * i / 48, z0 + z, .006) for i in range(48)], .0042, O_), cabeza)
for i in range(-5, 6):
    if i: a = i * .27; pesar(tubo('raya_d', [aro_d(a, z0 + z, .006) for z in (-.012, 0, .012)], .003, O_, False), cabeza)
fr = V((0, CR.y - CY - .030, z0 + .012)); esfera('cabeza_b', fr, .026, O_, cabeza, (.62, .42, 1.45)); esfera('gema_d', fr + V((0, -.006, 0)), .018, 'gema', cabeza, (.58, .45, 1.55))
arriba = V((0, CR.y, CR.z + CZ)); pesar(torno('modio', [(.052, .005), (.060, .016), (.056, .024), (.062, .038), (.052, .044), (0, .044)], 28, O_, Matrix.Translation(arriba)), cabeza)
R = .090; cd = arriba + V((0, 0, .046 + R))
for s in (1, -1):  # los cuernos abrazan el disco y abren las puntas
    P = [cd + V((s * x, 0, z)) for x, z in ((.012, -R - .004), (.056, -R + .006), (.100, -.044), (.120, .010), (.118, .062), (.108, .104), (.112, .142), (.134, .172))]; Q = []
    for i in range(29): t = i / 4; j = min(6, int(t)); f_ = t - j; a_, b_, c_, d_ = P[max(0, j - 1)], P[j], P[j + 1], P[min(7, j + 2)]; Q.append((b_ * 2 + (c_ - a_) * f_ + (a_ * 2 - b_ * 5 + c_ * 4 - d_) * f_ ** 2 + (b_ * 3 - a_ - c_ * 3 + d_) * f_ ** 3) / 2)
    pesar(tubo('cuerno', Q, .013, O_, False, 10, [.0155 * (1 - .82 * (i / 28) ** 1.6) for i in range(29)]), cabeza)
q = mira(cd, (0, -1, 0)); pesar(torno('disco', [(0, .022), (.030, .020), (.055, .013), (R - .008, .004), (R - .008, -.004), (.055, -.013), (.030, -.020), (0, -.022)], 36, 'sol', q), cabeza); pesar(torno('disco_r', [(R - .010, .008), (R, .007), (R, -.007), (R - .010, -.008)], 36, O_, q), cabeza)
for s in (1, -1):  # pendientes largos por delante del pelo
    px, pz = s * .080, ZO - .060; p = sobre_pelo(s * 1.0, pz, .012); p.x = px; esfera(f'aro{s}', p, .010, O_, cabeza, (1, .6, 1)); esfera(f'colgante{s}', p + V((0, -.002, -.030)), .017, O_, cabeza, (.72, .42, 1.25)); esfera(f'colgante_g{s}', p + V((0, -.006, -.030)), .011, 'gema', cabeza, (.72, .48, 1.3))

# --- vara de oro en la derecha, rematada en un anj
q = agarre('r'); tallo(q, 'vara', [(0, -1.02), (.012, -1.02), (.0125, .50), (0, .50)], O_, 'r'); tallo(q, 'puno', [(.013, -.075), (.017, -.070), (.017, .070), (.013, .075)], 'lapis', 'r'); en_mano = lambda p: {'hand_r': 1}
for z in (-1.0, -.30, -.09, .09, .30, .47): tallo(q, 'anilla', [(.012, z - .014), (.020, z - .008), (.020, z + .008), (.012, z + .014)], O_, 'r')
for a in range(8):  # umbela de papiro bajo el anj
    r = V((math.cos(a * math.pi / 4), math.sin(a * math.pi / 4), 0)); pesar(tubo('umbela', [q @ (r * (.010 + .032 * t ** 1.6) + V((0, 0, .47 + .075 * t))) for t in (0, .25, .5, .75, 1)], .007, 'lapis', False, 6, [.005, .007, .009, .011, .006]), en_mano)
ze = .635; bloque('anj_v', O_, q @ Matrix.Translation((0, 0, .570)), (.026, .020, .150), en_mano, .005)
bloque('anj_h', O_, q @ Matrix.Translation((0, 0, ze)), (.150, .020, .026), en_mano, .005)
lazo = [q @ V((.046 * math.sin(a) * (1 - .30 * math.cos(a)) * (.55 + .45 * paso(0, 1.4, a if a < math.pi else 2 * math.pi - a)), 0, ze + .078 - .072 * math.cos(a))) for a in [2 * math.pi * i / 32 for i in range(32)]]
pesar(tubo('anj_o', lazo, .0125, O_, True, 8), en_mano); esfera('anj_g', q @ V((0, 0, ze)), .017, 'gema', en_mano)

quitar(cuerpo, lambda p: not (p.y < .02 and p.z > ZV and escote(p) > -.012) and (p.z < ZH - .16 and por_brazo(p) < .02 and p.z > .13 or p.z > ZO + .085 or min((p - q).length for q in PEZON) < .055))  # ahí la tela va lisa y la piel asomaría
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
