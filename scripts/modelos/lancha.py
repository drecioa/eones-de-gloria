# La lancha de desembarco del «Día D» de Eisenhower, según las vistas de Diego: casco de chapa gris con costillas, suelo de tablas, puesto del timonel, dos pozos de ametralladora a popa y la rampa de proa con sus tirantes.
# No es de ningún personaje: lancha.ts la saca durante la habilidad. El origen está a ras de suelo, bajo el centro del casco, y avanza hacia -y. Se modela con la rampa bajada, para hornear el interior con luz; rampa.py la cierra y la deja caer.
from taller import OBRA
import bpy, bmesh, json, math, random
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(6)
from formas import *
OXIDO = (.24, .085, .028); GRIS, SUELO, HIERRO = 'gris_l', 'suelo_l', 'hierro_l'
material(GRIS, 'cuero', (.070, .080, .090), (.165, .182, .198), rug=(.50, .72), oxido=OXIDO); material(SUELO, 'cuero', (.062, .070, .076), (.150, .162, .170), rug=(.60, .82), oxido=OXIDO)
material(HIERRO, 'metal', (.085, .086, .090), (.27, .27, .28)); material('hueco_l', 'cuero', (.020, .022, .025), (.040, .044, .048))
PISO, BORDA, CUB = .36, 1.42, 1.38  # alturas del suelo, de la borda y de la cubierta de popa
BISAGRA, CAE, LARGA = V((0, -3.04, .33)), math.radians(12.5), 1.45  # la rampa bajada apoya la punta en el suelo
RA = Matrix((V((1, 0, 0)), V((0, -math.cos(CAE), -math.sin(CAE))), V((0, -math.sin(CAE), math.cos(CAE))))).transposed().to_4x4(); RA.translation = BISAGRA  # x, a lo largo, y hacia arriba de la rampa
POSTE = {s: V((s * 1.27, -3.02, 1.30)) for s in (1, -1)}; ANCLA = {s: RA @ V((s * 1.255, 1.04, .02)) for s in (1, -1)}

rig = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto')); sc.collection.objects.link(rig)
activar(rig); bpy.ops.object.mode_set(mode='EDIT')
for n, a, b, pa in (('lancha', V((0, 0, 0)), V((0, 0, .3)), None), ('rampa', BISAGRA, RA @ V((0, .3, 0)), 'lancha'), *((f'tirante_{l}', POSTE[s], ANCLA[s], 'lancha') for l, s in (('l', 1), ('r', -1)))):
    h = rig.data.edit_bones.new(n); h.head, h.tail = a, b; h.parent = rig.data.edit_bones[pa] if pa else None
bpy.ops.object.mode_set(mode='OBJECT')
en = lambda n: (lambda p: {n: 1})
LA, RM = en('lancha'), en('rampa')

# --- casco
W = lambda y, z: mezcla(1.07, 1.27, (z - .40) / 1.02) * (1 - .06 * paso(1.7, 3.1, y))  # media manga
alto = lambda y: BORDA + .27 * paso(-2.52, -2.74, y)  # la borda sube junto a la rampa
Y0, Y1 = -3.02, 3.10
for s in (1, -1):
    def lado(u, v): y = mezcla(Y0, Y1, u); z = mezcla(.40, alto(y), v); return V((s * W(y, z), y - .16 * (1 - v) * paso(.93, 1, u), z))
    o = rejilla('costado', lado, 60, 8, GRIS); grosor(o, .045); pesar(o, LA)
    def panza(u, v): y = mezcla(Y0, Y1 - .16, u); q = lado(u, 0); sube = .26 * paso(-2.0, -3.02, y) + .16 * paso(2.0, 3.0, y); return V((q.x * (1 - v), mezcla(q.y, y, v), mezcla(.40, .03 + sube, v)))
    pesar(rejilla('panza', panza, 40, 6, GRIS), LA)
    cinta = lambda z, y0, y1, h, n=40, s=s: [V((s * (W(y, z) + h), y, z)) for y in [mezcla(y0, y1, i / n) for i in range(n + 1)]]
    pesar(tubo('verduguillo', cinta(1.02, -2.98, 3.02, .030), .030, GRIS, False, 8), LA); pesar(tubo('junta', cinta(.66, -2.98, 2.98, .008), .012, GRIS, False, 6), LA); pesar(tubo('pantoque', cinta(.40, -2.98, 2.92, .004), .022, GRIS, False, 6), LA)
    pesar(tubo('regala', [V((s * (W(y, alto(y)) - .02), y, alto(y))) for y in [mezcla(-2.98, 3.08, i / 80) for i in range(81)]], .036, GRIS, False, 8), LA)
    for i in range(48): y = mezcla(-2.9, 2.9, i / 47); perno(V((s * (W(y, .70) + .002), y, .70)), V((s, 0, 0)), LA, .010, GRIS)
    for i in range(10):  # costillas de fuera, de la regala al verduguillo, y de dentro, hasta el suelo
        y = mezcla(-2.45, 2.75, i / 9); a, b = V((s * (W(y, 1.38) + .026), y, 1.38)), V((s * (W(y, 1.04) + .030), y, 1.04)); caja('costilla', Matrix.Translation((a + b) / 2) @ Matrix.Rotation(s * math.atan2(abs(a.x - b.x), .34), 4, 'Y'), (.055, .042, .36), GRIS, LA, .010)
        if y < 1.8: a, b = V((s * (W(y, 1.36) - .070), y, 1.36)), V((s * (W(y, PISO) - .070), y, PISO)); caja('cuaderna', Matrix.Translation((a + b) / 2) @ Matrix.Rotation(s * math.atan2(abs(a.x - b.x), 1), 4, 'Y'), (.050, .050, 1.0), GRIS, LA, .008)
    pesar(tubo('palmejar', [V((s * (W(y, 1.0) - .075), y, 1.0)) for y in (-2.9, -1, .5, 1.88)], .026, GRIS, False, 6), LA)
    for y in (-1.6, -.45, .7): c = V((s * (W(y, .90) - .085), y, .90)); pesar(tubo('argolla', [c + V((0, .042 * math.sin(a), -.045 - .042 * math.cos(a))) for a in [2 * math.pi * i / 12 for i in range(12)]], .009, HIERRO, True, 6), LA)
    # poste de proa y remate donde se agarra el tirante
    caja('poste', Matrix.Translation(V((s * 1.215, -3.02, 1.04))) @ Matrix.Rotation(s * .19, 4, 'Y'), (.10, .11, 1.30), GRIS, LA, .016); caja('remate', Matrix.Translation(V((s * 1.27, -2.92, 1.70))), (.13, .30, .05), GRIS, LA, .014)
    tapon(POSTE[s] - V((s * .03, 0, 0)), V((s, 0, 0)), .062, .075, HIERRO, LA, 16, .014)
    c = V((s * 1.235, 2.86, 1.18)); pesar(tubo('grillete', [c + V((s * .045, .05 * math.sin(a), -.07 * math.cos(a) - .05)) for a in [2 * math.pi * i / 14 for i in range(14)]], .014, HIERRO, True, 6), LA)
    pesar(tubo('bita', [V((s * 1.12, 2.98, 1.40)), V((s * 1.12, 2.98, 1.50))], .030, HIERRO, False, 10), LA)
pesar(rejilla('espejo', lambda u, v: (lambda z: V((mezcla(-1, 1, u) * W(3.1, z), 3.10 - .16 * (1 - v), z)))(mezcla(.40, BORDA, v)), 12, 8, GRIS), LA); pesar(rejilla('espejo_b', lambda u, v: V((mezcla(-1, 1, u) * W(2.94, .4), 2.94, mezcla(.40 - .21 * (1 - abs(2 * u - 1)), .40, v))), 16, 1, GRIS), LA)
for x in (-.75, 0, .75): caja('costilla_p', Matrix.Translation(V((x, 3.06, .92))) @ Matrix.Rotation(-.155, 4, 'X'), (.050, .050, .92), GRIS, LA, .010)

# --- dentro: tablas, mamparo y cubierta de popa
for i in range(23): y = -2.93 + .211 * i; caja('tabla', Matrix.Translation(V((0, y, PISO + random.uniform(-.004, .004)))), (2 * W(0, .42) - .10, .200, .040), SUELO, LA, .007)
for x in (-.9, -.32, .32, .9): [perno(V((x, -2.93 + .211 * i, PISO + .022)), V((0, 0, 1)), LA, .011, SUELO) for i in range(23)]
extruye('mamparo', [(s * (W(1.92, max(z, .40)) - .02), z) for s, z in ((-1, PISO), (1, PISO), (1, CUB), (-1, CUB))], Matrix.Translation((0, 1.94, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), .04, GRIS, LA)
for x in (-.80, -.40, 0, .40, .80): caja('montante', Matrix.Translation(V((x, 1.885, (PISO + CUB) / 2))), (.050, .045, CUB - PISO), GRIS, LA, .008)
o = rejilla('cubierta', lambda u, v: (lambda y: V((mezcla(-1, 1, u) * W(y, CUB), y, CUB)))(mezcla(1.88, 3.09, v)), 10, 8, SUELO); grosor(o, .03); pesar(o, LA); pesar(tubo('canto', [V((-1.2, 1.88, CUB)), V((1.2, 1.88, CUB))], .030, GRIS, False, 8), LA)
caja('motor', Matrix.Translation(V((.16, 2.44, CUB + .085))), (.94, .74, .17), GRIS, LA, .018); caja('motor_t', Matrix.Translation(V((.16, 2.44, CUB + .182))), (1.0, .80, .030), GRIS, LA, .010)
for x in (-.12, .44): pesar(tubo('asidero', [V((x - .09, 2.40, CUB + .19)), V((x - .09, 2.40, CUB + .245)), V((x + .09, 2.40, CUB + .245)), V((x + .09, 2.40, CUB + .19))], .011, HIERRO, False, 6), LA); [caja('bisagra', Matrix.Translation(V((x, 2.83, CUB + .19))), (.10, .06, .045), HIERRO, LA, .008)]
for s in (1, -1):  # pozos de las ametralladoras
    c = Matrix.Translation(V((s * .86, 2.74, CUB))); pesar(torno('pozo', [(.255, .012), (.255, .235), (.262, .250), (.292, .250), (.300, .235), (.300, .016), (.325, .012), (.325, -.01)], 32, GRIS, c), LA); pesar(torno('pozo_f', [(.262, .014), (0, .014)], 24, 'hueco_l', c), LA)
    for i in range(8): a = i * math.pi / 4; perno(c @ V((.300 * math.cos(a), .300 * math.sin(a), .13)), V((math.cos(a), math.sin(a), 0)), LA, .012, GRIS)
# puesto del timonel: parabrisas con su ventana, rueda y brocal
X_, Y_ = -.86, 1.93
for x in (-.27, .27): caja('mampara', Matrix.Translation(V((X_ + x, Y_ + .15, CUB + .24))), (.028, .34, .48), GRIS, LA, .008)
for (x, z), t in (((0, .11), (.55, .22)), ((0, .455), (.55, .05)), ((-.245, .32), (.06, .26)), ((.245, .32), (.06, .26))): caja('parabrisas', Matrix.Translation(V((X_ + x, Y_, CUB + z))), (t[0], .030, t[1]), GRIS, LA, .006)
RU = mira(V((X_, Y_ + .13, CUB + .26)), V((0, .85, .5))); pesar(tubo('timon', [RU @ V((.145 * math.cos(a), .145 * math.sin(a), 0)) for a in [2 * math.pi * i / 24 for i in range(24)]], .014, HIERRO, True, 8), LA)
for i in range(3): a = i * math.pi / 3; pesar(tubo('radio', [RU @ V((k * .145 * math.cos(a), k * .145 * math.sin(a), 0)) for k in (-1, 0, 1)], .009, HIERRO, False, 6), LA)
pesar(tubo('eje', [RU @ V((0, 0, .02)), RU @ V((0, 0, -.13))], .022, HIERRO, False, 8), LA); pesar(rejilla('brocal', lambda u, v: V((X_ + mezcla(-.27, .27, u), Y_ + mezcla(.02, .50, v), CUB + .018)), 2, 2, 'hueco_l'), LA)

# --- rampa: chapa con costillas por fuera y tacos para no resbalar por dentro
AN = lambda t: mezcla(1.09, 1.20, t / LARGA)  # media anchura
extruye('rampa', [(-AN(0), .02), (AN(0), .02), (AN(LARGA), LARGA - .06), (AN(LARGA) - .06, LARGA), (-AN(LARGA) + .06, LARGA), (-AN(LARGA), LARGA - .06)], RA @ Matrix.Translation((0, 0, -.045)), .045, SUELO, RM, .008)
for t in (.16, .45, .74, 1.03, 1.32): caja('taco', RA @ Matrix.Translation((0, t, .010)), (2 * AN(t) - .16, .034, .026), SUELO, RM, .008)
for t in (.30, .60, .89, 1.18):
    for s in (1, -1): caja('taco_c', RA @ Matrix.Translation((s * .78, t, .008)), (.46, .028, .020), SUELO, RM, .006)
for x in (-.88, -.44, 0, .44, .88): caja('nervio', RA @ Matrix.Translation((x, .72, -.066)), (.060, 1.32, .055), GRIS, RM, .010)
for s in (1, -1):
    caja('ranura', RA @ Matrix.Translation((s * .86, 1.37, .0015)), (.20, .075, .004), 'hueco_l', RM, 0); pesar(tubo('marco', [RA @ V((s * .86 + x * .115, 1.37 + y * .052, .004)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .010, SUELO, True, 5), RM)
    pesar(tubo('canto_r', [RA @ V((s * AN(t), t, -.02)) for t in (.03, .7, LARGA - .05)], .030, GRIS, False, 8), RM); tapon(RA @ V((s * 1.15, 1.04, .02)), V((s, 0, 0)), .055, .10, HIERRO, RM, 14, .012)
    for i in range(12): t = mezcla(.08, 1.38, i / 11); perno(RA @ V((s * (AN(t) - .055), t, .001)), RA.to_3x3() @ V((0, 0, 1)), RM, .011, SUELO)
for x in (-.88, 0, .88):
    pesar(tubo('charnela', [BISAGRA + V((x - .10, 0, -.02)), BISAGRA + V((x + .10, 0, -.02))], .040, HIERRO, False, 12), LA)
    for d in (-.13, .13): pesar(tubo('charnela_r', [BISAGRA + V((x + d - .028, 0, -.02)), BISAGRA + V((x + d + .028, 0, -.02))], .043, HIERRO, False, 12), RM)
pesar(tubo('umbral', [V((-1.06, -3.02, .33)), V((1.06, -3.02, .33))], .042, GRIS, False, 8), LA)
for l, s in (('l', 1), ('r', -1)):  # tirantes: dos barras con su tensor en medio
    a, b = POSTE[s] + V((s * .03, 0, 0)), ANCLA[s] + V((s * .01, 0, 0)); w = en(f'tirante_{l}'); d = (b - a).normalized(); L_ = (b - a).length; q = lambda k: a + d * L_ * k
    pesar(tubo('barra', [q(.03), q(.52)], .021, HIERRO, False, 8), w); pesar(tubo('barra', [q(.52), q(.97)], .017, HIERRO, False, 8), w); pesar(tubo('tensor', [q(.44), q(.46), q(.60), q(.62)], .036, HIERRO, False, 10, [.020, .036, .036, .020]), w)
    for k in (.03, .53, .97): tapon(q(k) - V((s * .022, 0, 0)), V((s, 0, 0)), .046, .050, HIERRO, w, 14, .012)

for o in piezas: o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
sc['acabado'] = json.dumps(ACABADO); sc['piezas'] = [o.name for o in piezas]; print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
