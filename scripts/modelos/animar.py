import numpy as np
# Anima el esqueleto con poses clave y cinemática inversa, y exporta el modelo para la web.
from taller import PERSONAJE, OBRA, TUNICA
import bpy, json, math
from mathutils import Vector as V, Matrix, Quaternion as Q
bpy.ops.wm.open_mainfile(filepath=OBRA + '/horneado.blend')
SOLDADO = PERSONAJE == 'espartano'; PERSONAJE = 'leonidas' if SOLDADO else PERSONAJE  # se mueve como su rey
sc = bpy.context.scene; sc.render.fps = 30; rig = bpy.data.objects['Esqueleto']
for o in [o for o in bpy.data.objects if o.name.startswith('_v')]: bpy.data.objects.remove(o)
# Huesos nuevos sin deformar el cuerpo: la punta de cada arma, de donde salen estelas y disparos, y las armas que se lanzan (martillo y rayo) o crecen (bastón).
PUNTA = dict(aquiles=(1.40, 0), juana=(.90, 1.40), thor=(.36, 0), anubis=(.86, 0), samurai=(.82, 0), cleopatra=(.30, .535), jaguar=(.72, 0), merlin=(.72, 0), medusa=(0, 0), gengis=(0, 0), zeus=(.80, 0), cesar=(.66, 0), arturo=(.98, 0), valquiria=(1.27, 0), barbanegra=(.74, 0), wukong=(1.0, 0),
    atenea=(.90, 0), hercules=(.88, 0), isis=(.68, 0), leonidas=(1.02, 0), hefesto=(.25, .34), adriano=(.74, 0), legionario=(.66, 0), ramses=(0, 0), momia=(0, 0), cid=(.92, 0), templario=(1.0, 0), jinete=(0, 0), odin=(1.34, 0), loki=(.42, 0), ragnar=(.62, 0), escudera=(.46, 0), amaterasu=(.17, 0), tomoe=(1.36, 0), musashi=(.84, .58),
    ninja=(.26, 0), viriato=(.66, 0), isabel=(.35, 0), capitan=(.86, 0), arcabucero=(.87, 0), quijote=(1.49, 0), lezo=(0, 0), tercio=(2.17, 0), cuauhtemoc=(.66, 0), moctezuma=(.48, 0), quetzalcoatl=(.64, 0), inmortal=(1.21, 0), guanyu=(1.48, 0), mulan=(.74, 0), terracota=(1.22, 0), gilgamesh=(.58, 0), boudica=(1.27, 0), druida=(.34, 0), morrigan=(0, 0), bonny=(.70, 0),
    mirmidon=(1.32, 0), arquero=(0, 0), trajano=(.66, 0), dama=(0, 0), pelayo=(.86, 0), almogavar=(.98, 0), agustina=(.655, 0), batu=(.84, 0), subotai=(0, 0), khutulun=(0, 0), chamana=(.30, 0), huitzilopochtli=(.84, 0), tezcatlipoca=(.45, 0), ciro=(1.21, 0), jerjes=(.50, 0), artemisia=(.64, 0), rostam=(.62, 0), anahita=(0, 0),
    suntzu=(.82, 0), nuwa=(0, 0), enkidu=(.75, 0), hammurabi=(.45, 0), enheduanna=(.17, 0), ishtar=(0, 0), marduk=(.68, 0), vercingetorix=(.90, 0), cuchulainn=(1.34, 0), chingshih=(.80, 0), drake=(0, 0), grace=(.82, 0), matasanos=(.47, 0), balduino=(.94, 0), godofredo=(1.12, 0), molay=(.92, 0), ricardo=(.52, 0), hospitalario=(.50, 0),
    guillermo=(.89, 0), bismarck=(.95, 0), federico=(0, 0), granadero=(.87, 0), baronrojo=(0, 0), hildegarda=(.50, 0), teutonico=(1.30, 0), constantino=(1.20, 0), belisario=(.84, 0), justiniano=(.40, 0), teodora=(.45, 0), varego=(.74, 0), ana=(.30, 0), ivan=(.55, 0), nevski=(.90, 0), pedro=(.86, 0), catalina=(.34, 0), rasputin=(0, 0), ilia=(.70, 0),
    lincoln=(.52, 0), grant=(.84, 0), sherman=(0, 0), tubman=(.17, 0), brigada=(1.18, 0), eisenhower=(0, 0), patton=(0, 0), macarthur=(0, 0), marine=(0, 0), rosie=(0, 0), napoleon=(.80, 0), luis=(-.90, 0), carlomagno=(.94, 0), richelieu=(0, 0), dartagnan=(1.0, 0), tudor=(.36, 0), enrique=(.94, 0), nelson=(.82, 0),
    wellington=(.86, 0), nightingale=(0, 0), soliman=(.40, 0), mehmed=(.82, 0), jenizaro=(.92, 0), barbarroja=(.80, 0), derviche=(0, 0), abderraman=(.45, 0), almanzor=(.84, 0), tariq=(1.32, 0), wallada=(.32, 0), averroes=(0, 0))[PERSONAJE]
def empuñadura(l):
    h = lambda n: rig.matrix_world @ rig.data.bones[f'{n}_{l}'].head_local
    m = h('hand'); dr = (h('middle_01') - m).normalized(); idx = (h('index_01') - h('pinky_01')).normalized(); palma = dr.cross(idx).normalized(); palma = -palma if palma.z > 0 else palma
    return m.lerp(h('middle_01'), .85) + palma * .034, ((idx - dr * idx.dot(dr) * .6).normalized() + dr * sc.get('tumba_' + l, 0)).normalized()
NUEVOS = {f'punta_{l}': (f'hand_{l}', (e := empuñadura(l))[0] + e[1] * z, e[1]) for l, z in zip('rl', PUNTA)}
for l, boca in dict(bonny=[('l', .24)], drake=[('r', .40)], sherman=[('r', .30)]).get(PERSONAJE, []):  # en las de fuego, la punta es la boca del cañón, que sigue los dedos
    c, eje = empuñadura(l); f = lambda n: rig.matrix_world @ rig.data.bones[f'{n}_{l}'].head_local; d = f('middle_01') - f('hand')
    NUEVOS[f'punta_{l}'] = (f'hand_{l}', c + eje * .045 + (d - eje * d.dot(eje)).normalized() * boca, eje)
if PERSONAJE in ('thor', 'zeus', 'hercules', 'wukong', 'atenea', 'hefesto', 'cleopatra', 'isabel', 'artemisia', 'capitan', 'arcabucero', 'eisenhower', 'macarthur', 'agustina', 'quijote', 'federico', 'granadero', 'balduino', 'druida', 'bismarck'):
    NUEVOS['arma'] = ('hand_r', *empuñadura('r')); g_ = bpy.data.objects['Armadura'].vertex_groups
    if 'arma' not in g_: g_['hand_r'].name = 'arma'  # el Gran Capitán lleva guante: su espada ya viene con grupo propio
if PERSONAJE == 'tercio':  # la pica corre dentro del puño, y su punta va con ella
    NUEVOS = {'arma': ('hand_r', *empuñadura('r')), 'punta_r': ('arma', *NUEVOS['punta_r'][1:]), 'punta_l': NUEVOS['punta_l']}; bpy.data.objects['Armadura'].vertex_groups['hand_r'].name = 'arma'
if PERSONAJE == 'capitan': NUEVOS['baston'] = ('hand_r', *empuñadura('r'))  # la bengala: en la mano o metida en el cinto
if PERSONAJE == 'guillermo':  # el sable, su vaina y el fiador, que cuelga de la guarda
    s_ = [V(sc['sable'][i:i + 3]) for i in (0, 3, 6)]; NUEVOS.update(arma=('hand_r', *empuñadura('r')), vaina=('pelvis', s_[0], s_[1]), fiador=('arma', V(sc['fiador'][:3]), V(sc['fiador'][3:])))
if PERSONAJE in ('arcabucero', 'capitan', 'federico', 'granadero', 'balduino', 'guillermo', 'bismarck'): NUEVOS['punta_r'] = ('arma', *NUEVOS['punta_r'][1:]); NUEVOS = {'arma': NUEVOS.pop('arma'), **NUEVOS}  # la punta va con el arma, que se cruza en la mano
if 'vaina' in sc: NUEVOS['vaina'] = ('pelvis', V([*sc['vaina']][:3]), V([*sc['vaina']][3:]))  # cuelga de la cadera y se ladea al correr y al desenvainar
if PERSONAJE == 'lezo':  # la espada va de la vaina a la mano izquierda y la pistola, de esa mano a la faja
    c, eje = empuñadura('l'); h = lambda n: rig.matrix_world @ rig.data.bones[n].head_local; d = h('middle_01_l') - h('hand_l'); d = (d - eje * d.dot(eje)).normalized()
    NUEVOS.update(arma=('pelvis', V([*sc['espada']][:3]), V([*sc['espada']][3:6])), pistola=('hand_l', c, eje), punta_l=('hand_l', c + d * sc['boca'][0] + eje * sc['boca'][1], d))
if 'cuenco' in sc:  # la Dama lo lleva entre las dos manos: sigue al pecho, siempre derecho, y las manos van a él
    CUENCO = V([*sc['cuenco']]); NUEVOS['arma'] = ('spine_03', CUENCO, V((0, 0, 1))); bpy.data.objects['Armadura'].vertex_groups['hand_r'].name = 'arma'
if 'funda' in sc:  # Patton: el revólver va de la funda a la mano y la fusta pasa de una mano a la otra; la funda cuelga de la cadera
    f_ = [V(sc['funda'][i:i + 3]) for i in (0, 3, 6, 9)]; NUEVOS.update(funda=('pelvis', f_[0], V((0, 0, 1))), arma=('hand_r', *empuñadura('r')), fusta=('hand_l', *empuñadura('l')))
    c, eje = empuñadura('r'); h = lambda n: rig.matrix_world @ rig.data.bones[n].head_local; d = h('middle_01_r') - h('hand_r'); NUEVOS['punta_r'] = ('hand_r', c + (d - eje * d.dot(eje)).normalized() * sc['boca'][0] + eje * sc['boca'][1], eje)
if 'fusil' in sc:  # Marine: el fusil va de las manos a colgar del hombro, y Rosie cuelga la remachadora del cinturón; «mastil» es el pie del asta de Iwo Jima, a la que el juego ata la bandera
    f_ = [V(sc['fusil'][i:i + 3]) for i in (0, 3, 6)]; ALCE, INCLINA = sc['fusil'][10:12]
    NUEVOS.update(arma=('hand_r', f_[0], f_[1])); NUEVOS['punta_r'] = ('arma', f_[0] + f_[1] * sc['fusil'][9] + f_[2] * ALCE, f_[1]); NUEVOS = {'arma': NUEVOS.pop('arma'), **NUEVOS, **({'mastil': ('Root', V((0, 0, 0)), V((0, 0, 1)))} if PERSONAJE == 'marine' else {})}
    # de qué hueso cuelga, dónde queda la empuñadura y hacia dónde miran el cañón y el lomo; y de dónde la coge la izquierda, a lo largo del cañón y por encima
    PERCHA, SOSTEN = dict(marine=(('spine_03', V((-.205, .205, 1.04)), V((.05, .06, 1)), V((-.25, 1, 0))), (.36, .012)), rosie=(('pelvis', V((-.212, .124, 1.099)), V((0, 0, -1)), V((0, -1, 0))), (.215, .072)))[PERSONAJE]
if PERSONAJE in ('eisenhower', 'macarthur'): c, eje = empuñadura('r'); h = lambda n: rig.matrix_world @ rig.data.bones[n].head_local; d = h('middle_01_r') - h('hand_r'); NUEVOS['punta_r'] = ('hand_r', c + (d - eje * d.dot(eje)).normalized() * sc['boca'][0] + eje * sc['boca'][1], eje)
if 'gafas' in sc: M_ = lambda x: Matrix([x[i:i + 4] for i in (0, 4, 8, 12)]); G0, G1 = M_(sc['gafas']), M_(sc['gafas_b']); NUEVOS.update(gafas=('head', G0.translation, G0.to_3x3() @ V((0, 0, 1))), arma=('hand_l', *empuñadura('l')))  # Barón Rojo: las gafas van de la frente a los ojos y el mapa, en la izquierda
if 'arco' in sc:  # las palas se doblan, la cuerda sigue a la mano y una flecha sale del carcaj
    a_, f_ = [*sc['arco']], [*sc['flecha']]; ARCO0 = dict(c=V(a_[:3]), ej=V(a_[3:6]), fr=V(a_[6:9]), alto=a_[9], hondo=a_[10])
    NUEVOS.update({n: ('hand_l', ARCO0['c'] + ARCO0['ej'] * s * .2 * ARCO0['alto'], ARCO0['ej'] * s) for n, s in (('arco_a', 1), ('arco_b', -1))}, cuerda=('hand_l', ARCO0['c'] - ARCO0['fr'] * ARCO0['hondo'], ARCO0['ej']), flecha=('spine_03', V(f_[:3]), V(f_[3:])))
if PERSONAJE == 'ishtar': NUEVOS['arma'] = ('hand_l', ARCO0['c'], ARCO0['ej']); VARILLAS = (.22, .42, .58, .72, .86, 1.)  # el arco se deshace en luz durante el encantamiento; las varillas de las alas, como en su armadura
if PERSONAJE == 'ramses':  # lleva el carcaj a la cadera, y en la carga cambia el arco por la espada
    k_ = [*sc['carcaj']]; NUEVOS.update(arco=('hand_l', ARCO0['c'], ARCO0['ej']), carcaj=('pelvis', V(k_[:3]), V(k_[3:])), arma=('hand_r', *empuñadura('r')), flecha=('pelvis', *NUEVOS['flecha'][1:]))
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for n, (pa, c, d) in NUEVOS.items():
    b = rig.data.edit_bones.new(n); inv = rig.matrix_world.inverted(); b.head = inv @ c; b.tail = inv @ (c + d * .05); b.parent = rig.data.edit_bones[pa]
bpy.ops.object.mode_set(mode='OBJECT')
W = rig.matrix_world; B = {b.name: b for b in rig.data.bones}
REST = {n: W @ b.matrix_local for n, b in B.items()}; H = {n: W @ b.head_local for n, b in B.items()}; T = {n: W @ b.tail_local for n, b in B.items()}
ORDEN = []
def rec(b):
    ORDEN.append(b.name)
    for c in b.children: rec(c)
for b in rig.data.bones:
    if not b.parent: rec(b)
def afinar_muslos():
    """Quita la parte del muslo que siempre tapa la falda y mete hacia el hueso la del borde, para que no la atraviesen al dar el paso."""
    import bmesh
    tunica = TUNICA and PERSONAJE != 'balduino'  # el sobretodo de Balduino es largo, pero debajo lleva piernas de malla
    from mathutils.bvhtree import BVHTree
    mallas = [bpy.data.objects[n] for n in ('Cuerpo', 'Armadura')]; pesos = {}
    for o in mallas:
        g = {x.index: x.name for x in o.vertex_groups}
        pesos[o.name] = [{l: sum(x.weight for x in v.groups if g[x.group].startswith(('thigh_' + l, 'pelvis', 'spine_01', 'calf_' + l))) for l in 'lr'} for v in o.data.vertices]
    arm = mallas[1]; p = pesos['Armadura']
    falda = BVHTree.FromPolygons([arm.matrix_world @ v.co for v in arm.data.vertices], [f.vertices for f in arm.data.polygons if all(max(p[i].values()) > .7 for i in f.vertices)])
    for o in mallas:
        me = o.data; g = {x.index: x.name for x in o.vertex_groups}; inv = o.matrix_world.inverted(); mete = {}
        for v in me.vertices:
            q = o.matrix_world @ v.co; cadera = [('thigh_l' if q.x > 0 else 'thigh_r') for x in v.groups if g[x.group] == 'pelvis' and x.weight > .15 and q.z < H['thigh_l'].z + .02]
            for n in cadera + [g[x.group] for x in v.groups if x.weight >= .15 and g[x.group].startswith(('thigh_', 'calf_'))]:
                muslo = n[0] == 't'; h, c = (H['thigh_' + n[-1]], H['calf_' + n[-1]]) if muslo else (H['calf_' + n[-1]], H['foot_' + n[-1]]); d = c - h; t = (q - h).dot(d) / d.length_squared; eje = h + d * t; r = q - eje
                if -.1 < t < (1 if muslo else .75) and .02 < r.length < (1 if not tunica else .130 - .045 * t if muslo else .09):  # con túnica, lo que está más lejos del hueso ya no es pierna, sino otra falda
                    # el otro muslo de un calzón no es falda. Solo cuenta el rayo que sale de frente: de refilón, el abrigo se taparía a sí mismo
                    mete[v.index] = [float(any((k_ := falda.ray_cast(q + d_ * (.004 if o is arm else -.03), d_, .18)[0]) and (PERSONAJE not in ('patton', 'baronrojo') or k_.x * q.x > 0) for d_ in (r.normalized(), V((0, math.copysign(1, r.y), 0))) if o is not arm or abs(v.normal.dot(d_)) > .6)), eje, max(0, min(1, (t - .1) / .15 if muslo else (.75 - t) / .2)), muslo]
        vecinos = {i: [] for i in mete}
        for e in me.edges:
            a, b = e.vertices
            if a in mete and b in mete: vecinos[a].append(b); vecinos[b].append(a)
        for vuelta in range(8):  # el borde entre lo tapado y lo que se ve queda gradual
            nuevo = {i: min(m[0], sum(mete[j][0] for j in vecinos[i]) / len(vecinos[i])) if vecinos[i] else 0 for i, m in mete.items()}
            for i, k in nuevo.items(): mete[i][0] = k
            if vuelta == 1: tapados = {i for i, k in nuevo.items() if k > .99 and mete[i][3] and not tunica}  # la espinilla no se quita: al levantar el pie se ve
        for i, (k, eje, sube, _) in mete.items(): me.vertices[i].co = inv @ (o.matrix_world @ me.vertices[i].co).lerp(eje, (.30 if tunica else .45) * k * sube)
        if tunica and o is arm:  # de dos faldas, la de dentro sobra donde la de fuera la tapa, salvo cerca del borde
            baja = lambda i: sum(p[i].values()) > .9  # el centro reparte su peso entre las dos piernas
            capas = BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [f.vertices for f in me.polygons if all(map(baja, f.vertices))])
            tapados = {v.index for v in me.vertices if baja(v.index) and (q := o.matrix_world @ v.co).z < H['thigh_l'].z and (d_ := V((q.x, q.y, 0))).length > .08 and capas.ray_cast(q + d_.normalized() * .006, d_.normalized(), .16)[0]}
            for _ in range(3): tapados -= {i for e in me.edges for i, j in (e.vertices, reversed(e.vertices)) if j not in tapados}
        bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); sobran = [f for f in bm.faces if all(v.index in tapados for v in f.verts)]
        bmesh.ops.delete(bm, geom=sobran, context='FACES'); bm.to_mesh(me); bm.free()
        print('muslos', o.name, len(mete), sum(m[0] > .5 for m in mete.values()), 'caras fuera', len(sobran))
if PERSONAJE not in ('tercio', 'arcabucero', 'capitan', 'eisenhower', 'macarthur', 'marine', 'granadero', 'rosie', 'guillermo'): afinar_muslos()  # los pantalones de los generales no son falda; los gregüescos van sueltos y los quijotes son de acero: los tomaría por muslos tapados y los rompería
rot = lambda ej, g: Matrix.Rotation(math.radians(g), 3, ej)
def marco(d, p):
    d = d.normalized(); p = (p - d * p.dot(d)).normalized(); return Matrix((d, p, d.cross(p))).transposed()
# ejes de las manos y del escudo en reposo (los mismos que usa sastre.py)
def agarre(l):
    m = H['hand_' + l]; dr = (H['middle_01_' + l] - m).normalized(); idx = (H['index_01_' + l] - H['pinky_01_' + l]).normalized()
    palma = dr.cross(idx).normalized(); palma = -palma if palma.z > 0 else palma
    return dr, ((idx - dr * idx.dot(dr) * .6).normalized() + dr * sc.get('tumba_' + l, 0)).normalized(), m.lerp(H['middle_01_' + l], .85) + palma * .034 - m
DR, ARMA0, PUNO = {}, {}, {}
for l in 'lr': DR[l], ARMA0[l], PUNO[l] = agarre(l)
da = (H['hand_l'] - H['lowerarm_l']).normalized(); esc0 = V((.8, 0, .6)); esc0 = (esc0 - da * esc0.dot(da)).normalized()

BASE = dict(pel=V((0, .02, -.035)), pyaw=-14, ppit=2, prol=0, yaw=10, pit=0, rol=0, hyaw=8, hpit=2,
            manoD=V((-.44, -.10, 1.20)), codoD=V((-.6, .8, -.3)), lanza=V((.03, -.10, 1)),
            manoI=V((.40, -.27, 1.14)), codoI=V((.8, .6, -.4)), escudo=V((.62, -.78, .08)),
            pieI=V((.150, -.17, 0)), pieIy=10, talI=0, pieD=V((-.165, .15, 0)), pieDy=-42, talD=0, garra=1, alto=0, giro=0, tumba=0, vuelta=0, hrol=0, boca=.6)  # boca: 1 abierta como en el modelo, 0 cerrada; solo la usa quien tiene hueso «mandibula»
def pose(**k): p = dict(BASE); p.update(k); return p
# Segundos que cada parte se adelanta (o se retrasa): la cadera arrastra al tronco, el tronco a los brazos y el arma llega la última.
ADELANTO = dict(pel=.05, pyaw=.05, ppit=.05, prol=.04, yaw=.03, pit=.03, rol=.03, pieI=.05, pieIy=.05, talI=.05, pieD=.05, pieDy=.05, talD=.05, alto=.0, lanza=-.02, asta=-.02, garra=-.02, hpit=-.03, hyaw=.0)
def curva(ts, xs, t):
    """Cúbica monótona: pasa por cada pose sin pararse en las intermedias y sin pasarse de largo."""
    if t <= ts[0]: return xs[0]
    if t >= ts[-1]: return xs[-1]
    i = max(k for k in range(len(ts) - 1) if ts[k] <= t); h = [b - a for a, b in zip(ts, ts[1:])]; d = [(b - a) / w for a, b, w in zip(xs, xs[1:], h)]
    m = lambda k: 0 if k in (0, len(ts) - 1) or d[k - 1] * d[k] <= 0 else 3 * (h[k - 1] + h[k]) / ((2 * h[k] + h[k - 1]) / d[k - 1] + (h[k] + 2 * h[k - 1]) / d[k])
    u = (t - ts[i]) / h[i]; return xs[i] * (1 + 2 * u) * (1 - u) ** 2 + m(i) * h[i] * u * (1 - u) ** 2 + xs[i + 1] * u * u * (3 - 2 * u) - m(i + 1) * h[i] * u * u * (1 - u)
APOYADA = {'cleopatra': ('manoI', 'asta', 1.09), 'isis': ('manoD', 'lanza', 1.04), 'anubis': ('manoD', 'lanza', 1.34), 'atenea': ('manoD', 'lanza', 1.17), 'leonidas': ('manoD', 'lanza', 1.035), 'tercio': ('manoD', 'lanza', 1.33), 'arquero': ('manoI', 'asta', .74), 'ramses': ('manoI', 'asta', .74), 'federico': ('manoD', 'vara', .985), 'bismarck': ('manoD', 'vara', -.965), 'balduino': ('manoD', 'vara', -.980)}  # mano, vara que lleva y cuánto baja esta desde el puño; en negativo si la sostiene con la punta hacia abajo
# Topes de una articulación humana, en grados: muñeca hacia el índice, hacia el meñique y hacia la palma o el dorso, y giro del antebrazo
RADIAL, CUBITAL, FLEXION, PRONACION = 20, 35, 60, 80
HUMANOS = {'hercules', 'juana', 'cleopatra', 'isis', 'anubis', 'zeus', 'atenea', 'arquero', 'ramses', 'hefesto', 'momia', 'medusa', 'leonidas', 'dama', 'isabel', 'artemisia', 'patton', 'tercio', 'arcabucero', 'capitan', 'lezo', 'eisenhower', 'macarthur', 'agustina', 'marine', 'quijote', 'federico', 'granadero', 'rosie', 'balduino', 'ishtar', 'baronrojo', 'druida', 'guillermo', 'bismarck'}  # shortcut: solo quien ya tiene las posturas ajustadas a los topes; añadir a los demás al rehacer cada modelo
TOMA = {'index': (6, 70, 22), 'middle': (8, 72, 24), 'ring': (10, 72, 24), 'pinky': (14, 68, 22), 'thumb': (75, -10, 0)}  # con «toma» a 1, la izquierda abraza un bulto grueso: los dedos por delante y el pulgar por detrás
def muneca(l, A, R):
    """Giro del antebrazo y de la mano más parecidos a A y R que puede hacer una persona. Los dos se miden desde el reposo."""
    e = (H['hand_' + l] - H['lowerarm_' + l]).normalized(); idx = H['index_01_' + l] - H['pinky_01_' + l]; pal = e.cross(idx).normalized(); lado = pal.cross(e)
    q = (A.transposed() @ R).to_quaternion(); t = 2 * math.atan2(V((q.x, q.y, q.z)).dot(e), q.w); t = (t + math.pi) % (2 * math.pi) - math.pi
    s = (Matrix.Rotation(-t, 3, e) @ q.to_matrix()).to_quaternion(); s = V(s.axis) * math.degrees(s.angle) if s.angle <= math.pi else V(s.axis) * (math.degrees(s.angle) - 360)
    s = pal * max(-CUBITAL, min(RADIAL, s.dot(pal))) + lado * max(-FLEXION, min(FLEXION, s.dot(lado)))  # girar sobre la normal de la palma lleva la mano hacia el índice
    A = A @ Matrix.Rotation(max(-math.radians(PRONACION), min(math.radians(PRONACION), t)), 3, e)
    return A, A @ Matrix.Rotation(math.radians(s.length), 3, s) if s.length > 1e-4 else A

def inter(ps, t):
    ts = [a for a, _ in ps]; r = {}
    for k in ps[0][1]:
        xs = [p[k] for _, p in ps]; tk = t + ADELANTO.get(k, 0)
        r[k] = None if xs[0] is None else V([curva(ts, [x[j] for x in xs], tk) for j in range(3)]) if isinstance(xs[0], V) else curva(ts, xs, tk)
    return r

def envaina(M, p):
    """La espada dentro de la vaina, que cuelga de la cadera. funda: 1 en la vaina, 0 en la mano; pomo: 1 con la mano en la espada envainada; vuelca: 0 con la palma sobre el pomo, 1 en la empuñadura para tirar; saca: metros fuera."""
    P = M['pelvis'] @ REST['pelvis'].inverted(); c, eje = REST['vaina'].translation, V([*sc['vaina']][3:]); X = [*sc['envaina']]
    P = P @ Matrix.Translation(c) @ (rot('X', p['ladea']) @ rot('Y', p['abre'])).to_4x4() @ Matrix.Translation(-c); M['vaina'] = P @ REST['vaina']
    S = P @ Matrix.Translation(-eje * p['saca']) @ Matrix([X[i:i + 4] for i in (0, 4, 8, 12)]); p['_espada'] = S @ REST['arma']; a = math.pi / 2 * p['vuelca']; hoja = S.to_3x3() @ ARMA0['r']
    k = p['pomo']; p['manoD'] = p['manoD'].lerp(S @ (H['hand_r'] + PUNO['r']) - hoja * .112 * (1 - p['vuelca']), k); p['lanza'] = p['lanza'].normalized().lerp(P.to_3x3() @ V((1, 0, 0)) * math.cos(a) + hoja * math.sin(a), k)
    if 'lleva' in p:  # el Gran Capitán: `posa` lleva la izquierda a la boca de la vaina para ladearla, y `mete` lleva la derecha al sitio de la bengala en el cinto
        puno = S @ (H['hand_r'] + PUNO['r']); p['manoI'] = p['manoI'].lerp(puno + hoja * .182, p['posa'])
        p['asta'] = p['asta'].normalized().lerp(-hoja, p['posa'])
        p['_cinto'] = P @ Matrix.Translation(CINTO[0]) @ ARMA0['r'].rotation_difference(CINTO[1]).to_matrix().to_4x4() @ Matrix.Translation(-H['hand_r'] - PUNO['r'])
        p['manoD'] = p['manoD'].lerp(p['_cinto'] @ (H['hand_r'] + PUNO['r']), p['mete']); p['lanza'] = p['lanza'].lerp(P.to_3x3() @ CINTO[1], p['mete'])
CINTO = V((.165, -.245, 1.13)), V((-.10, -.30, .95)).normalized()  # dónde va el puño de la bengala cuando la lleva al cinto, y hacia dónde mira la perilla
def pomo(M, p):
    """Lezo: la vaina cuelga de la cadera derecha. pomo: 1 con la palma derecha en el pomo; ase: 1 con la izquierda en la empuñadura envainada; saca: metros fuera de la vaina; guarda: 1 con la izquierda en la faja, donde deja la pistola."""
    P = M['pelvis'] @ REST['pelvis'].inverted(); X = V([*sc['envaina']]); e = [V([*sc['espada']][i:i + 3]) for i in (0, 3, 6)]; g, cd, up = (V([*sc['faja']][i:i + 3]) for i in (0, 3, 6)); c = REST['vaina'].translation; puno = e[0] - X
    p['_faja'] = P @ lleva(g, marco(up, cd), *en_mano('l')); p['_blande'] = p['asta']
    G = P @ Matrix.Translation(c) @ (rot('X', p['ladea']) @ rot('Y', p['abre'])).to_4x4() @ Matrix.Translation(-c); M['vaina'] = G @ REST['vaina']; S = G @ Matrix.Translation(-e[1] * p['saca']); p['_espada'] = S @ Matrix.Translation(-X); R = S.to_3x3(); Rp = P.to_3x3()
    va = lambda k, **a: p.update({n: p[n].normalized().lerp(v, k) if n[0] != 'm' else p[n].lerp(v, k) for n, v in a.items()})
    va(p['pomo'], manoD=G @ (puno - e[1] * .122), lanza=Rp @ V((1, -.25, .10)).normalized(), dedosD=Rp @ V((-.15, -1, -.42)).normalized())
    va(p['guarda'], manoI=P @ g, asta=Rp @ up, dedosI=Rp @ cd); va(p['ase'], manoI=S @ puno, asta=R @ e[1], dedosI=R @ e[2])
def plantar(M, p):
    """El sable del Káiser con su vaina. vpos, veje y vfilo: dónde está la empuñadura y hacia dónde miran la punta y la guarda; cadera: 0 en el sitio, 1 sujeto a la cadera; coge: 1 con la izquierda en la boca de la vaina;
    saca: metros de hoja fuera; funda: 1 la hoja en la vaina, 0 en la mano; ase: 1 con la derecha en el sable; vuelca: 0 con la palma sobre el pomo, 1 en la empuñadura."""
    P = M['pelvis'] @ REST['pelvis'].inverted(); c = p['vpos'] * TALLA; R = marco(p['veje'], p['vfilo']); k = p['cadera']; c = c.lerp(P @ c, k); R = R.to_quaternion().slerp((P.to_3x3() @ R).to_quaternion(), k).to_matrix(); z = R.col[0]
    X = lleva(c, R, s_[0], marco(s_[1], s_[2])); M['vaina'] = X @ REST['vaina']; p['_espada'] = Matrix.Translation(-z * p['saca']) @ X @ REST['arma']
    p['manoD'] = p['manoD'].lerp(c - z * (p['saca'] + .104 * (1 - p['vuelca'])), p['ase']); p['lanza'] = p['lanza'].normalized().lerp(z, p['ase'] * p['vuelca'])
    k = p['coge']; p['manoI'] = p['manoI'].lerp(c + z * .235, k); p['asta'] = p['asta'].normalized().lerp(-z, k); p['dedosI'] = p['dedosI'].normalized().lerp(P.to_3x3() @ V((-.8, -.45, -.4)), k)
def lleva(c, R, c0, R0): return Matrix.Translation(c) @ (R @ R0.transposed()).to_4x4() @ Matrix.Translation(-c0)  # de un agarre a otro
def en_mano(l): return H['hand_' + l] + PUNO[l], marco(ARMA0[l], DR[l])
def entre(a, b, k): return Matrix.Translation(a.translation.lerp(b.translation, k)) @ a.to_quaternion().slerp(b.to_quaternion(), k).to_matrix().to_4x4()
def armar(M, p):
    """Pone la espada y la pistola de Lezo. blande: 0 la espada en la vaina, 1 en la mano; apunta: 1 con la hoja donde dice asta, aunque la muñeca no llegue; pistola: 0 en la faja, 1 en la mano."""
    h = M['hand_l'] @ REST['hand_l'].inverted(); c0, R0 = en_mano('l'); c = h @ c0; e = [V([*sc['espada']][i:i + 3]) for i in (0, 3, 6)]
    E = h @ lleva(c0, R0, e[0], marco(e[1], e[2])); G = Q().slerp((E.to_3x3() @ e[1]).rotation_difference(p['_blande']), p['apunta']).to_matrix().to_4x4(); E = Matrix.Translation(c) @ G @ Matrix.Translation(-c) @ E
    M['arma'] = entre(p['_espada'] @ REST['arma'], E @ REST['arma'], p['blande']); M['pistola'] = entre(p['_faja'] @ REST['pistola'], h @ REST['pistola'], p['pistola'])
def resolver(p):
    """Devuelve la matriz de mundo de cada hueso para la pose p."""
    M = {}
    def fk(n):  # sigue al padre sin girar
        pa = B[n].parent; M[n] = (M[pa.name] @ REST[pa.name].inverted() @ REST[n]) if pa else REST[n].copy()
    def gira(n, R): m = M[n]; M[n] = Matrix.Translation(m.translation) @ (R @ REST[n].to_3x3()).to_4x4()
    Rp = rot('Z', p['pyaw']) @ rot('X', p['ppit']) @ rot('Y', p['prol'])
    Rc = rot('Z', p['pyaw'] + p['yaw']) @ rot('X', p['ppit'] + p['pit']) @ rot('Y', p['rol'])
    qp, qc = Rp.to_quaternion(), Rc.to_quaternion()
    def dos(a, b, obj, polo, polo0, fin):  # cinemática inversa de dos huesos
        s = M[a].translation; l1 = (H[b] - H[a]).length; l2 = (H[fin] - H[b]).length
        d = obj - s; L = min(d.length, (l1 + l2) * .995); d.normalize(); polo = (polo - d * polo.dot(d)).normalized()
        x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); c = s + d * x + polo * math.sqrt(max(0, l1 * l1 - x * x)); f = s + d * L
        for n, u, v, u0 in ((a, s, c, H[b] - H[a]), (b, c, f, H[fin] - H[b])):
            M[n] = Matrix.Translation(u) @ (marco(v - u, polo) @ marco(u0, polo0).transposed() @ REST[n].to_3x3()).to_4x4()
        return f
    for n in ORDEN:
        if n == 'vaina': continue  # ya la puso envaina()
        fk(n)
        if n == 'pelvis': M[n].translation = M[n].translation + p['pel']; gira(n, Rp); 'vaina' in B and {'lezo': pomo, 'guillermo': plantar}.get(PERSONAJE, envaina)(M, p)
        elif n.startswith('spine'):
            gira(n, qp.slerp(qc, int(n[-1]) / 3).to_matrix())
            if n == 'spine_03' and 'cuenco' in p: acunar(M, p)
            if n == 'spine_01' and p.get('espalda') and p.get('asta'):  # 1 con el dorso de la izquierda apoyado en los riñones: gira y se inclina con ellos
                P = M[n] @ REST[n].inverted(); p['manoI'] = p['manoI'].lerp(P @ (BASE['manoI'] * TALLA), p['espalda'])
                for k in ('codoI', 'asta', 'dedosI'): p[k] = p[k].normalized().lerp(P.to_3x3() @ BASE[k].normalized(), p['espalda'])
        elif n in ('neck_01', 'head'):
            R = rot('Z', p['hyaw']) @ rot('X', p['hpit']) @ rot('Y', p['hrol']); gira(n, qc.slerp(R.to_quaternion(), .5 if n == 'neck_01' else 1).to_matrix())
        elif n == 'mandibula': gira(n, M['head'].to_3x3() @ REST['head'].to_3x3().transposed() @ rot('X', 27 * (p['boca'] - 1)))
        elif n.startswith('clavicle'):  # el hombro acompaña a la mano cuando sube o se adelanta
            l = n[-1]; m = p['manoD' if l == 'r' else 'manoI']; s = -1 if l == 'r' else 1
            sube = max(0, min(1, (m.z - 1.45) / .6)) * 26; av = max(-1, min(1, (M[n].translation.y - m.y - .25) / .5)) * 14
            gira(n, rot('Y', -s * sube) @ rot('Z', -s * av) @ Rc)
        elif n.startswith('thigh'):
            l = n[-1]; L_ = 'I' if l == 'l' else 'D'; pie, y, tal = p['pie' + L_], p[f'pie{L_}y'], p['tal' + L_]
            Rf = rot('Z', y) @ rot('X', tal); bola = H['ball_' + l] - H['foot_' + l]
            tob = V((pie.x, pie.y, pie.z + H['foot_' + l].z)) + rot('Z', y) @ bola - Rf @ bola
            polo = rot('Z', y * .8 + p['pyaw'] * .2) @ V((0, -1, 0)) - V((0, 0, p['tumba']))
            dos(n, 'calf_' + l, tob, polo, V((0, -1, 0)), 'foot_' + l); M['_' + l] = Rf
        elif n.startswith('calf'):
            l = n[-1]  # ya calculado por dos()
            l_ = 'I' if l == 'l' else 'D'
            pie, y, tal = p['pie' + l_], p[f'pie{l_}y'], p['tal' + l_]; Rf = M['_' + l]; bola = H['ball_' + l] - H['foot_' + l]
            tob = V((pie.x, pie.y, pie.z + H['foot_' + l].z)) + rot('Z', y) @ bola - Rf @ bola
            dos('thigh_' + l, n, tob, rot('Z', y * .8 + p['pyaw'] * .2) @ V((0, -1, 0)) - V((0, 0, p['tumba'])), V((0, -1, 0)), 'foot_' + l)
        elif n.startswith('foot'): gira(n, M['_' + n[-1]])
        elif n.startswith('ball'): gira(n, rot('Z', p['pieIy' if n[-1] == 'l' else 'pieDy']))
        elif n.startswith('lowerarm'):
            l = n[-1]; L_ = 'I' if l == 'l' else 'D'; polo0 = H[n] - (H['upperarm_' + l] + H['hand_' + l]) / 2
            m = p['mano' + L_]; br = p.get('brazo' + L_)
            if br:  # al correr el brazo es un péndulo que cuelga del hombro: balanceo, ángulo del codo y cuánto se abre
                hacia = lambda g, x: V((x, -math.sin(math.radians(g)), -math.cos(math.radians(g)))).normalized(); s_ = 1 if l == 'l' else -1
                h = M['upperarm_' + l].translation; c = h + hacia(br[0], s_ * br[2]) * (H[n] - H['upperarm_' + l]).length; m = c + hacia(br[0] + br[1], -s_ * (br[3] if len(br) > 3 else .22)) * (H['hand_' + l] - H[n]).length
                p['codo' + L_] = c - (h + m) / 2
            arma = p['lanza'] if l == 'r' else p.get('asta')
            if arma:  # la mano gira para que el arma apunte donde toca y cierre alrededor de ella
                d = arma.normalized(); an = (m - M['upperarm_' + l].translation); an = p.get('dedos' + L_) or (V((0, 0, -1)) if L_ == CUELGA.get(PERSONAJE) else an); an = (an - d * an.dot(d)).normalized()
                M['_mano' + l] = marco(d, an) @ marco(ARMA0[l], DR[l]).transposed(); m = m if br else m - M['_mano' + l] @ PUNO[l]
            dos('upperarm_' + l, n, m, p['codo' + L_], polo0, 'hand_' + l)
            if arma and PERSONAJE in HUMANOS:  # al frenar la muñeca se mueve el puño, así que se repite hasta que mano y brazo encajan
                for _ in range(6):
                    A = M[n].to_3x3() @ REST[n].to_3x3().transposed(); fl = A @ (H['hand_' + l] - H[n]); fl = dd.normalized().lerp(fl.normalized(), p.get('nat' + L_, 0)) if (dd := p.get('dedos' + L_)) else fl; an = (fl - d * fl.dot(d)).normalized()
                    A, M['_mano' + l] = muneca(l, A, marco(d, an) @ marco(ARMA0[l], DR[l]).transposed())
                    dos('upperarm_' + l, n, m if br else p['mano' + L_] - M['_mano' + l] @ PUNO[l], p['codo' + L_], polo0, 'hand_' + l)
                A, M['_mano' + l] = muneca(l, M[n].to_3x3() @ REST[n].to_3x3().transposed(), M['_mano' + l]); M[n] = Matrix.Translation(M[n].translation) @ (A @ REST[n].to_3x3()).to_4x4()
                if l == 'l': p['asta'] = M['_manol'] @ ARMA0['l']  # el paño sigue al asta tal como ha quedado
            if l == 'l' and not arma and p['escudo']:
                e = (M[n].to_3x3() @ REST[n].to_3x3().transposed()); d = (e @ da).normalized(); w = p['escudo'] - d * p['escudo'].dot(d)
                M[n] = Matrix.Translation(M[n].translation) @ (marco(d, w) @ marco(da, esc0).transposed() @ REST[n].to_3x3()).to_4x4()
        elif n.startswith('hand') and '_mano' + n[-1] in M: gira(n, M['_mano' + n[-1]])
        elif n.split('_')[0] in ('index', 'middle', 'ring', 'pinky', 'thumb'):  # puños cerrados
            l = n[-1]; j = int(n.split('_')[1]); f = n.split('_')[0]
            hd = (H['middle_01_' + l] - H['hand_' + l]).normalized(); ej = (H['index_01_' + l] - H['pinky_01_' + l]).normalized(); pal = hd.cross(ej); pal = -pal if pal.z > 0 else pal
            if f == 'thumb': g = (12, 28, 30)[j - 1] + (60, 60, 50)[j - 1] * max(0, p.get('garraD', 0) - 1) * (l == 'r'); ej = hd  # más de 1: puño vacío, con el pulgar cruzado
            else: g = (1 - p.get('senala', 0) * (f == 'index' and l == 'l')) * {'r': (62, 78, 45), 'l': (50, 70, 40)}[l][j - 1] * (p['garraD'] if 'garraD' in p and l == 'r' else p['garraI'] if 'garraI' in p else p['garra'] if (PERSONAJE, l) in (('cleopatra', 'r'), ('capitan', 'l'), ('agustina', 'l'), ('druida', 'l')) or PERSONAJE == 'dama' or not (p['lanza'] if l == 'r' else p.get('asta')) and not (l == 'l' and p['escudo']) else 1)
            if l == 'l' and 'toma' in p: g += (TOMA[f][j - 1] - g) * p['toma']
            if l == 'r' and 'indice' in p: g = g + ((4 if f == 'index' else (62, 78, 45)[j - 1]) - g) * p['indice']  # estira el índice y recoge los demás para señalar
            u = (T[n] - H[n]).normalized(); obj = pal if f != 'thumb' else (H['pinky_01_' + l] - H['index_01_' + l]).normalized() * .3 + pal
            eje = u.cross(obj).normalized()
            if f == 'thumb' and PERSONAJE == 'hefesto': g = (34, 42, 46)[j - 1]; eje = eje if j == 1 else pal.cross(hd).normalized()  # el pulgar abraza el mango por delante de los dedos
            pa = B[n].parent.name
            RM = M[pa].to_3x3() @ REST[pa].to_3x3().transposed()
            M[n] = Matrix.Translation(M[n].translation) @ (RM @ Matrix.Rotation(math.radians(g), 3, eje) @ REST[n].to_3x3()).to_4x4()
        elif n.startswith('bandera'):  # el paño vuela hacia atrás y ondea alrededor del asta
            k = int(n[-1]) / sum(x.startswith('bandera') for x in B); eje0, vuelo0 = V(sc['bandera'][3:6]), V(sc['bandera'][6:]); d = p['asta'].normalized()
            w = Matrix.Rotation(math.radians(p['viento'] + (10 + 30 * k) * math.sin(p['fase'] - 9.4 * k)), 3, d) @ V((0, 1, 0))  # onda viajera: vuelta y media a lo largo del paño, más amplia hacia la punta
            cae = Matrix.Rotation(math.radians(14 * k), 3, d.cross(w))  # el peso de la tela vence la punta
            tuerce = Matrix.Rotation(math.radians(16 * k * math.sin(p['fase'] - 9.4 * k + 1.2)), 3, w)  # el borde de arriba y el de abajo no van a la vez
            M[n] = Matrix.Translation(M[n].translation) @ (cae @ tuerce @ marco(d, w) @ marco(eje0, vuelo0).transposed() @ REST[n].to_3x3()).to_4x4()
        elif PERSONAJE == 'ishtar' and n.startswith(('ala', 'plumas')):  # abre: 0 el ala plegada del modelo, 1 extendida, con el abanico de plumas repartido de abajo a la punta
            pl = n[0] == 'p'; s = 1 if n[6 if pl else 3] == 'l' else -1; g = 6 + 88 * VARILLAS[int(n[7])] ** 1.3 if pl else 16 if n[-1] == '1' else 52
            gira(n, Rc @ rot('Z', s * 20 * p['abre']) @ rot('Y', -s * (g * p['abre'] + p['ala'] * (.55 if pl else .4))))
        elif n.startswith('ala'):  # alas: suben con «ala», se recogen con «pliega» y la punta exagera a la raíz
            s = 1 if n[3] == 'l' else -1; k = 1 if n[-1] == '1' else 1.7
            gira(n, Rc @ rot('Z', s * p['pliega'] * k) @ rot('Y', -s * p['ala'] * k))
        elif n.startswith('manto'):  # delantero del manto: se aparta hacia fuera y hacia atrás para dejar salir el brazo
            s, a_ = (1, p['abreI']) if n[5] == 'l' else (-1, p['abreD']); gira(n, Rc @ rot('Z', s * a_) @ rot('Y', -s * .4 * a_))
        elif n == 'arma' and 'cuenco' in p: M[n] = p['_cuenco'] @ REST[n].to_3x3().to_4x4()
        elif n == 'arma' and p.get('recta'):  # la muñeca no llega a poner el arma en línea con el brazo: el resto lo gira dentro del puño
            R = M['hand_r'].to_3x3() @ REST['hand_r'].to_3x3().transposed(); q = (R @ ARMA0['r']).rotation_difference(M['hand_r'].translation - M['upperarm_r'].translation); gira(n, Matrix.Rotation(q.angle * p['recta'], 3, q.axis) @ R)
        elif n == 'arma' and 'resbala' in p:  # la pica apunta siempre donde dice «lanza», y el bastón de Federico o el sable de Bismarck, donde dice «vara»; filo lo gira en el puño, y con natD a 1 va fijo a la mano; resbala es cuánto asoma por delante del puño, en metros
            g = M['hand_r'].to_3x3() @ REST['hand_r'].to_3x3().transposed(); d = p.get('vara', p['lanza']).normalized().lerp(g @ ARMA0['r'], p.get('natD', 0)).normalized(); M[n] = Matrix.Translation(M['hand_r'].translation + g @ PUNO['r'] + d * p['resbala']) @ (Matrix.Rotation(math.radians(p.get('filo', 0)), 3, d) @ (g @ ARMA0['r']).rotation_difference(d).to_matrix() @ g @ REST[n].to_3x3()).to_4x4()
        elif n == 'arma' and 'colgado' in p:  # colgado: 0 en la mano, apuntando a «canon» con el lomo hacia «lomo»; 1 colgado de su percha: el hombro derecho del marine o el cinturón de Rosie
            g = M['hand_r'].to_3x3() @ REST['hand_r'].to_3x3().transposed(); S = M[PERCHA[0]] @ REST[PERCHA[0]].inverted(); quita = marco(f_[1], f_[2]).transposed(); k = p['colgado']
            a_, b_ = marco(p['canon'], p['lomo']) @ quita, S.to_3x3() @ marco(*PERCHA[2:]) @ quita
            M[n] = Matrix.Translation((M['hand_r'].translation + g @ PUNO['r']).lerp(S @ PERCHA[1], k)) @ (a_.to_quaternion().slerp(b_.to_quaternion(), k).to_matrix() @ REST[n].to_3x3()).to_4x4()
        elif n == 'mastil' and 'pie_asta' in p: M[n] = Matrix.Translation(p['pie_asta']) @ (V((0, 0, 1)).rotation_difference(p['asta_']).to_matrix() @ REST[n].to_3x3()).to_4x4()
        elif n == 'arma' and 'panza' in p:  # el arcabuz apunta donde dice «lanza», con el disparador hacia «panza»; la espada de Balduino, donde dice «vara», con el plano hacia «panza»
            vara, plano, k = p.get('vara', p['lanza']), p['panza'], p.get('firme', 0)
            if k: g = M['hand_r'].to_3x3() @ REST['hand_r'].to_3x3().inverted(); eje = g @ ARMA0['r']; vara, plano = vara.normalized().lerp(eje, k), plano.normalized().lerp(eje.cross(g @ DR['r']).normalized(), k)  # firme: cuánto sigue a la mano, con el filo en línea con los nudillos
            c = M['hand_r'] @ REST['hand_r'].inverted() @ (H['hand_r'] + PUNO['r']); M[n] = Matrix.Translation(c) @ (marco(vara, plano) @ marco(ARMA0['r'], ARMA0['r'].to_track_quat('Z', 'Y') @ V((0, 1, 0))).transposed()).to_4x4() @ Matrix.Translation(-H['hand_r'] - PUNO['r']) @ REST[n]
        elif n == 'baston':  # de la mano al cinto; resbala_b es cuánto asoma de más por delante del puño, en metros
            E = p['_cinto'] @ REST[n]; k = p['lleva']; h = M['hand_r'] @ REST['hand_r'].inverted(); c = h @ (H['hand_r'] + PUNO['r']); eje = h.to_3x3() @ ARMA0['r']; m = Matrix.Translation(c) @ Q().slerp(eje.rotation_difference(p['lanza']), p['apunta']).to_matrix().to_4x4() @ Matrix.Translation(eje * p['resbala_b'] - c) @ M[n]
            M[n] = Matrix.Translation(E.translation.lerp(m.translation, k)) @ E.to_quaternion().slerp(m.to_quaternion(), k).to_matrix().to_4x4()
        elif n == 'arma' and p['vuelta']:  # gira el arma dentro del puño, sin mover la mano
            gira(n, M['hand_r'].to_3x3() @ REST['hand_r'].to_3x3().transposed() @ Matrix.Rotation(math.radians(p['vuelta']), 3, DR['r']))
        elif 'vaina' in B and PERSONAJE != 'lezo' and (n == 'arma' or n == 'punta_r' and PERSONAJE == 'agustina'):  # a Lezo se la pone armar(); la mecha de Agustina va en punta_r
            h = M['hand_r'] @ REST['hand_r'].inverted(); c = h @ (H['hand_r'] + PUNO['r']); hoja = h.to_3x3() @ ARMA0['r']  # apunta: la muñeca no llega a alinear hoja y brazo, así que la empuñadura se cruza en la palma
            M[n] = Matrix.Translation(c) @ Q().slerp(hoja.rotation_difference(p['lanza']), p['apunta']).to_matrix().to_4x4() @ Matrix.Translation(-c) @ M[n]
            k = p['funda'] * (n == 'arma'); E = p['_espada']; M[n] = Matrix.Translation(M[n].translation.lerp(E.translation, k)) @ M[n].to_quaternion().slerp(E.to_quaternion(), k).to_matrix().to_4x4()
        elif n == 'fiador': gira(n, V(sc['fiador'][3:]).rotation_difference(V((.05 * math.sin(p['fase']), .07 * math.sin(p['fase'] + 1), -1)).lerp(V((-.8, -.6, .03)), min(1, max(0, p['tumba'])))).to_matrix())  # siempre a plomo, y tendido si él cae
        elif n.startswith('cola'):
            k = int(n[-1]); gira(n, Rp @ rot('Z', 9 * k * math.sin(p['fase'] - .8 * k)) @ rot('X', 4 * k * math.sin(p['fase'] - .8 * k + 1)))
    if 'gafas' in B: h = M['head'] @ REST['head'].inverted(); M['gafas'] = h @ entre(G0, G1, p['calza']) @ G0.inverted() @ REST['gafas']
    if 'cuerda' in B: tensar(M, p)
    if 'funda' in B: enfundar(M, p)
    if PERSONAJE == 'lezo': armar(M, p)
    return M
def enfundar(M, p):
    """empuña: 0 el revólver en la funda, 1 en la mano derecha. pasa: 0 la fusta en la derecha, 1 en el puño izquierdo, por donde la agarró."""
    mano = lambda l: M['hand_' + l] @ REST['hand_' + l].inverted(); pel = M['pelvis'].to_3x3() @ REST['pelvis'].to_3x3().transposed(); mus = M['thigh_l'].to_3x3() @ REST['thigh_l'].to_3x3().transposed()
    M['funda'] = Matrix.Translation(M['funda'].translation) @ (pel.to_quaternion().slerp(mus.to_quaternion(), .30).to_matrix() @ REST['funda'].to_3x3()).to_4x4()
    _, g, baja, alza_ = (V(sc['funda'][i:i + 3]) for i in (0, 3, 6, 9)); cr, Rr = en_mano('r'); cl, Rl = en_mano('l')
    M['arma'] = entre(M['funda'] @ REST['funda'].inverted() @ lleva(g, marco(alza_, baja), cr, Rr) @ REST['arma'], mano('r') @ REST['arma'], p['empuña'])
    f = mano('r') @ lleva(cr, Rr, cl, Rl) @ REST['fusta']
    if p['pasa'] < .01: enfundar.agarre = M['hand_l'].inverted() @ f
    M['fusta'] = entre(f, M['hand_l'] @ enfundar.agarre, p['pasa'])
def acunar(M, p):
    """Pone el cuenco delante del pecho y lleva las manos debajo. cuenco es cuánto se aparta de su sitio; aseD y aseI, cuánto lo coge cada mano: 1 del todo, 0 nada."""
    A = M['spine_03'] @ REST['spine_03'].inverted(); f = A.to_3x3() @ V((0, -1, 0)); G = Matrix.Rotation(math.atan2(f.x, -f.y), 3, 'Z'); c = A @ (CUENCO + p['cuenco']); p['_cuenco'] = Matrix.Translation(c) @ G.to_4x4()
    for l, s, eje in (('D', -1, 'lanza'), ('I', 1, 'asta')):
        k = p['ase' + l]
        for clave, v in (('mano' + l, c + G @ V((s * .088, .012, .058))), (eje, G @ V((s * .71, -.47, .42))), ('dedos' + l, G @ V((-s * .55, -.83, -.02)))): p[clave] = p[clave].lerp(v, k)
def tensar(M, p):
    """Coloca la cuerda, las palas y la flecha. tensa = cuánto va la cuerda con la mano; coge = si la mano lleva la flecha."""
    A = M['hand_l'] @ REST['hand_l'].inverted(); R = A.to_3x3(); c, ej, fr = A @ ARCO0['c'], R @ ARCO0['ej'], R @ ARCO0['fr']; eje = ej.cross(fr)
    Rd = M['hand_r'].to_3x3() @ REST['hand_r'].to_3x3().transposed(); dedos = M['hand_r'].translation + Rd @ (PUNO['r'] + DR['r'] * .012); medio = (c - fr * ARCO0['hondo']).lerp(dedos, p['tensa']); tira = (c - medio).dot(fr)
    L, h, piv = ARCO0['alto'], ARCO0['hondo'], .2 * ARCO0['alto']; lo, hi = 0, .7
    for _ in range(18):  # la cuerda no estira: se busca cuánto se doblan las palas para que llegue
        g = (lo + hi) / 2; z, y = piv + (L - piv) * math.cos(g) - h * math.sin(g), h * math.cos(g) + (L - piv) * math.sin(g); lo, hi = (g, hi) if math.hypot(z, tira - y) > L else (lo, g)
    for n, s in (('arco_a', 1), ('arco_b', -1)): M[n] = Matrix.Translation(c + ej * s * piv) @ (Matrix.Rotation(-s * g, 3, eje) @ R @ REST[n].to_3x3()).to_4x4()
    M['cuerda'] = Matrix.Translation(medio) @ (R @ REST['cuerda'].to_3x3()).to_4x4()
    if p['coge'] > .001:  # en la mano la flecha mira siempre al arco, y nunca hacia abajo
        hacia = c + ej * .035 - dedos; hacia.z = max(hacia.z, 0); F = M['flecha']
        G = (REST['flecha'].to_3x3() @ V((0, -1, 0))).rotation_difference(hacia).to_matrix() @ REST['flecha'].to_3x3()
        M['flecha'] = Matrix.Translation(F.translation.lerp(dedos, p['coge'])) @ F.to_quaternion().slerp(G.to_quaternion(), p['coge']).to_matrix().to_4x4()

TALLA = H['upperarm_l'].z / 1.526
CUELGA = dict(averroes='D', **{n: 'I' for n in 'anahita nuwa hospitalario tubman nightingale carlomagno tudor'.split()})  # manos que llevan un farol, un cuenco o un orbe: siempre hacia abajo y sin pasar del hombro
AMBAS = {'samurai': -.135, 'wukong': .42, 'tomoe': .42, 'guanyu': .42, 'godofredo': -.14, 'varego': -.26, 'lincoln': -.20, 'brigada': .34, 'jenizaro': .34}  # el arma se coge con las dos manos: distancia de la izquierda a la derecha
DEL_JUEGO = ('capa', 'sierpe')
def hacer(nombre, dur, ps, extra=None, bucle=False):
    act = bpy.data.actions.new(nombre); act.use_fake_user = True
    rig.animation_data_create(); rig.animation_data.action = act
    n = round(dur * 30); muestras = []
    for i in range(n + 1):
        t = 0. if bucle and i == n else i / 30
        p = inter(ps, t)
        p['fase'] = 2 * math.pi * (t / dur) * max(1, round(dur / .9))  # ondas enteras: el bucle no salta
        if extra: extra(p, t / dur)
        if (m := CUELGA.get(PERSONAJE)): p['asta' if m == 'I' else 'lanza'] = V((0, -1, 0)); p['mano' + m].z = min(p['mano' + m].z, 1.36)
        if PERSONAJE in ESTILOS:  # posturas escritas a la talla de Aquiles
            for k in ('pel', 'manoD', 'manoI', 'pieD', 'pieI'): p[k] = p[k] * TALLA
            if PERSONAJE in AMBAS and nombre != 'monta': p['asta'] = p['lanza']; p['manoI'] = p['manoD'] + p['lanza'].normalized() * AMBAS[PERSONAJE]
        for k in ('pel', 'manoD', 'manoI', 'pieD', 'pieI'): p[k] = rot('Z', p['giro']) @ (p[k] + V((0, 0, p['alto'])))
        for k in ('codoD', 'codoI', 'lanza', 'escudo', 'asta', *(('canon', 'lomo') if 'canon' in p else ()), *(('dedosD', 'dedosI') if 'cuenco' in p or 'empuña' in p or ('pomo' in p or 'carga' in p) and p.get('dedosD') else ())): p[k] = p.get(k) and rot('Z', p['giro']) @ p[k]
        for k in ('pyaw', 'hyaw', 'pieDy', 'pieIy'): p[k] += p['giro']
        if PERSONAJE in APOYADA: m, k, x = APOYADA[PERSONAJE]; p[m].z = max(p[m].z, (x - p.get('resbala', 0)) * p[k].normalized().z)  # se apoya en el suelo, no lo atraviesa
        if 'junta' in p: p['manoI'] = p['manoI'].lerp(p['manoD'] + p['lanza'].normalized() * p['sep'], p['junta']); p['asta'] = p['asta'].lerp(p['lanza'], p['junta'])  # la izquierda va al asta (1), a sep metros de la derecha, o se queda donde estaba (0)
        if 'canon' in p:  # el puño coge el fusil por la garganta, que sube hacia el cañón; suelta: 1 si la derecha no lo lleva; sosten: 1 con la izquierda bajo el guardamanos
            c, s = p['canon'].normalized(), p['lomo']; s = (s - c * s.dot(c)).normalized(); p['lanza'] = (c * math.cos(INCLINA) + s * math.sin(INCLINA)).lerp(p['lanza'].normalized(), p['suelta']).normalized()
            p['manoI'] = p['manoI'].lerp(p['manoD'] + c * SOSTEN[0] + s * SOSTEN[1], p['sosten']); p['asta'] = p['asta'].normalized().lerp(c, p['sosten']).normalized(); 'cogeD' in p and iza(p)
            if INCLINA > 1: p['dedosD'] = c.lerp((p.get('dedosD') or c).normalized(), p['suelta'])  # se coge como una pistola: los dedos, hacia donde apunta
        muestras.append((i, p))
    previo = {}
    for i, p in muestras:
        if i % 2 and i != n and PERSONAJE not in ('artemisia', 'capitan', 'lezo', 'agustina', 'hercules', 'guillermo'): continue  # la clava cae deprisa; a los otros, su mano se da la vuelta deprisa y la espada quieta en la vaina se saldría entre dos claves
        M = resolver(p)
        for b in ORDEN:
            if b.startswith(DEL_JUEGO) and nombre != 'monta': continue  # las mueve el juego: capa.ts y serpientes.ts
            pb = rig.pose.bones[b]; pa = B[b].parent
            if b.startswith('capa'):  # al galope vuela hacia atrás en ondas que bajan por la tela
                c, f = int(b[4]), int(b[-1]); M[b] = M[pa.name] @ REST[pa.name].inverted() @ REST[b]; o_ = M[b].translation.copy(); M[b] = Matrix.Translation(o_) @ rot('X', (52, 14, 8, -2, -6)[f - 1] + (5 + 2.5 * f) * math.sin(2 * p['fase'] - 1.1 * f + .5 * c)).to_4x4() @ Matrix.Translation(-o_) @ M[b]
            loc = (REST[pa.name].inverted() @ REST[b]).inverted() @ (M[pa.name].inverted() @ M[b]) if pa else REST[b].inverted() @ M[b]
            l, q, _ = loc.decompose()
            if b in previo: q.make_compatible(previo[b])
            previo[b] = q.copy(); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=i)
            k = {'flecha': p.get('sale'), **({'arma': p['carga']} if 'carga' in p else {})} if PERSONAJE != 'ramses' else {'flecha': p['sale'] * (1 - p['carga']), 'arma': p['carga'], **dict.fromkeys(('arco', 'arco_a', 'arco_b', 'cuerda', 'carcaj'), 1 - p['carga'])}
            if PERSONAJE == 'ishtar': k = {'flecha': p['sale'], **dict.fromkeys(('arma', 'arco_a', 'arco_b', 'cuerda'), p['carga'])}
            if b in k: pb.scale = V((1, 1, 1)) * max(.001, k[b]); pb.keyframe_insert('scale', frame=i)
            if b == 'punta_r' and PERSONAJE == 'agustina' or b in ('pelvis', 'gafas', 'cuerda', 'flecha', 'fusta', 'baston', 'pistola') or b == 'arma' and ('cuenco' in p or 'empuña' in p or 'vaina' in B or 'resbala' in p or 'panza' in p or 'colgado' in p) or b == 'mastil' or b == 'vaina' and PERSONAJE == 'guillermo': pb.location = l; pb.keyframe_insert('location', frame=i)
    return act

def iza(p):
    """Los que alzan el asta: la agarran siempre por el mismo punto («porD» y «porI», en metros desde el pie), así que según se empina avanzan hacia el pie, un paso con cada tirón.
    «coge» es cuánto la cogen, «sitio» dónde acaba cada uno respecto al que manda, «retraso» lo que tarda en seguir el tirón, y «llega» y «lejos», cuándo da su primer paso y desde cuántos metros por detrás."""
    T, r, mio = p['reloj'], p['retraso'], p['mio']; g = lambda t: math.radians(curva(*map(list, zip(*IZADO)), t)); L = (p['porD'] + p['porI']) / 2; suave = lambda k: (lambda k: k * k * (3 - 2 * k))(max(0, min(1, k)))
    cerca = lambda t: L * (math.cos(g(t)) - math.cos(math.radians(IZADO[-1][1]))); lejos = p['lejos'] + (0 if mio else cerca(p['llega'] + .5)); raiz = mio * LEJOS * (1 - max(0, min(1, (T - TIRONES[0]) / 1.4)))  # poderes.ts lo adelanta a él esos metros a la vez
    k = suave((T - p['llega'] - r) / .45); o = lejos + (cerca(T - r) - lejos) * k - raiz
    d = V((0, math.cos(g(T)), math.sin(g(T)))); pie = PIE_ASTA + V((0, -raiz, curva([TIRONES[0], 3.2, 3.7, 3.8], [0, .10, .10, 0], T))) - p['sitio']; p['pie_asta'], p['asta_'] = pie, d
    for l, eje in (('D', 'lanza'), ('I', 'asta')): k = p['coge' + l]; p['mano' + l] = (p['mano' + l] + V((0, o, 0))).lerp(pie + d * p['por' + l], k); p[eje] = p[eje].lerp(d, k).normalized()
    p['pel'] = p['pel'] + V((0, o, 0)); delante = 'I' if p['zurdo'] else 'D'
    for l in 'DI':
        y = lejos; z = 0
        for t in (p['llega'], *TIRONES): k = suave((T - t - r - (.02 if l == delante else .24)) / .26); n = cerca(t + .62); z += math.sin(math.pi * k) * min(.10, .03 + .16 * abs(n - y)); y += (n - y) * k
        p['pie' + l] = p['pie' + l] + V((0, y - raiz, z)); p['tal' + l] += 260 * z
    if mio and T < .3:  # llega corriendo: clava el pie izquierdo por delante y el cuerpo lo alcanza; el juego lo lleva esos FRENA metros
        k = 1 - T / .3; p['pieI'] = p['pieI'] + V((0, -FRENA * k * k, 0)); p['pieD'] = p['pieD'] + V((0, .34 * k, .12 * math.sin(math.pi * min(1, k * 1.2)))); p['talD'] += 45 * k
def respira(p, u):
    s = math.sin(u * 2 * math.pi); s2 = math.sin(u * 2 * math.pi - .7)
    p['pel'] = p['pel'] + V((.010 * math.sin(u * 2 * math.pi + .5), 0, .005 * s)); p['pit'] += -1.6 * s; p['manoI'] = p['manoI'] + V((0, 0, .010 * s2))
    if 'ala' in p: p['ala'] += 5 * s2
    p['rol'] += .8 * math.sin(u * 2 * math.pi + .5); p['hyaw'] += 5 * math.sin(u * 2 * math.pi + 1.2); p['hpit'] += 1.2 * s2
# --- posturas de cada personaje: base, armado del golpe, impacto y remate; lo que no se dice queda como en la base
LIBRE = dict(escudo=None, manoI=V((.40, -.06, 1.06)), codoI=V((.8, .7, -.1)))
TAJO = dict(base=dict(manoD=V((-.36, -.32, 1.12)), codoD=V((-.8, .6, -.2)), lanza=V((.14, -.70, .66)), **LIBRE),
            alza=dict(manoD=V((-.28, .02, 1.86)), codoD=V((-.9, .2, .1)), lanza=V((.10, .80, .60)), manoI=V((.40, -.34, 1.26))),
            golpe=dict(manoD=V((-.04, -.98, 1.26)), codoD=V((-1, .1, -.2)), lanza=V((.10, -.98, -.16)), manoI=V((.46, .02, 1.12))),
            hunde=dict(manoD=V((.02, -.98, 1.04)), lanza=V((.20, -.86, -.48))), carrera=dict(lanza=V((-.10, -.62, .78))))
CONJURO = dict(alza=dict(pel=V((0, .06, -.04)), pit=-6, manoD=V((-.36, -.12, 1.58)), lanza=V((-.06, .22, 1)), manoI=V((.40, -.30, 1.40))),
               golpe=dict(pel=V((0, -.14, -.07)), pyaw=6, ppit=5, yaw=16, pit=6, manoD=V((-.20, -.66, 1.42)), lanza=V((.04, -.62, .78)), manoI=V((.28, -.62, 1.36)), pieI=V((.14, -.36, 0)), talD=12),
               hunde=dict(manoD=V((-.20, -.68, 1.40))))
def con(e, **k): return {f: {**e.get(f, {}), **k.get(f, {})} for f in {*e, *k}}
ESTILOS = {
    'thor': con(TAJO, base=dict(manoD=V((-.44, -.20, 1.08)), lanza=V((-.05, -.66, .60)))),
    # erguido, con el cetro plantado y el puño en el cinturón; golpea de arriba abajo con la luna
    'anubis': dict(base=dict(pel=V((0, .02, -.02)), pyaw=-10, yaw=4, hyaw=6, hpit=0, manoD=V((-.45, -.30, 1.20)), codoD=V((-.5, .8, -.5)), lanza=V((.02, -.02, 1)), escudo=None, manoI=V((.22, -.24, 1.02)), codoI=V((1, .35, -.1)), pieI=V((.135, -.13, 0)), pieD=V((-.15, .09, 0)), pieDy=-32),
                   alza=dict(pel=V((0, .08, -.06)), pyaw=-28, yaw=-18, pit=-6, hyaw=2, manoD=V((-.44, -.08, 1.70)), codoD=V((-.9, .3, -.3)), lanza=V((.02, .30, .95)), manoI=V((.30, -.46, 1.24)), codoI=V((.8, .5, -.5)), pieI=V((.135, -.26, .05)), talI=-12),
                   golpe=dict(manoD=V((-.10, -.84, 1.12)), codoD=V((-.7, .3, -.6)), lanza=V((.04, -.90, .42)), manoI=V((.46, -.04, 1.06)), codoI=V((.7, .7, -.3))),
                   hunde=dict(manoD=V((-.06, -.82, .98)), lanza=V((.05, -.97, .22))), carrera=dict(lanza=V((.06, -.60, .80)))),
    'samurai': con(TAJO, base=dict(manoD=V((-.08, -.42, 1.18)), codoD=V((-.9, .3, -.5)), codoI=V((.9, .3, -.5)), lanza=V((.04, -.72, .70)), escudo=None),
                   alza=dict(manoD=V((-.06, -.16, 1.80)), lanza=V((.02, .62, .78))), golpe=dict(manoD=V((-.03, -.88, 1.24)), lanza=V((.03, -.99, -.06))), hunde=dict(manoD=V((-.01, -.86, 1.04)), lanza=V((.05, -.90, -.42))), carrera=dict(manoD=V((-.16, -.60, 1.16)), lanza=V((.10, -.50, .86)))),
    'jaguar': con(TAJO, base=dict(escudo=V((.62, -.78, .08)), manoI=V((.40, -.27, 1.14)), codoI=V((.8, .6, -.4))), alza=dict(manoI=V((.20, -.42, 1.28)), escudo=V((.25, -.95, .10))), golpe=dict(manoI=V((.46, -.42, 1.02)), escudo=V((.85, -.5, .1))), carrera=dict(escudo=V((.45, -.88, .08)))),
    'merlin': con(CONJURO, base=dict(manoD=V((-.44, -.28, 1.18)), lanza=V((.02, -.04, 1)), **LIBRE, garra=.35)),
    'medusa': con(CONJURO, base=dict(lanza=None, escudo=None, garra=.42, manoD=V((-.46, -.30, 1.20)), manoI=V((.44, -.36, 1.34)), codoD=V((-.8, .5, -.5)), codoI=V((.8, .5, -.5)), hpit=6),
                  alza=dict(lanza=None, manoD=V((-.56, -.02, 1.58)), manoI=V((.56, -.02, 1.62)), pit=-10, hpit=-8), golpe=dict(lanza=None, manoD=V((-.30, -.68, 1.40)), manoI=V((.30, -.70, 1.46)), pit=12, hpit=10), hunde=dict(lanza=None, manoD=V((-.32, -.70, 1.36)))),
    # tensa el arco de perfil y suelta la flecha en el golpe
    'gengis': dict(base=dict(lanza=None, escudo=None, garra=.6, manoD=V((-.36, -.12, 1.06)), codoD=V((-.7, .7, -.1)), manoI=V((.36, -.36, 1.14)), codoI=V((.8, .6, -.4)), asta=V((.30, -.25, 1))),
                   alza=dict(pel=V((0, .03, -.05)), pyaw=-38, yaw=-24, hyaw=4, manoI=V((.06, -.74, 1.54)), asta=V((.10, 0, 1)), manoD=V((-.10, .02, 1.56)), codoD=V((-.7, .8, .15)), garra=1, pieI=V((.10, -.26, 0)), pieD=V((-.13, .20, 0))),
                   golpe=dict(pel=V((0, .02, -.05)), pyaw=-38, yaw=-28, hyaw=4, manoI=V((.06, -.76, 1.54)), asta=V((.10, -.06, 1)), manoD=V((-.24, .24, 1.54)), codoD=V((-.7, .8, .1)), garra=.3, pieI=V((.10, -.26, 0)), pieD=V((-.13, .20, 0))), hunde={}),
    # César y la Valquiria pinchan; Arturo y Barbanegra tajan
    'cesar': con(TAJO, base=dict(manoD=V((-.38, -.30, 1.10)), lanza=V((.16, -.80, .52))), alza=dict(manoD=V((-.44, .16, 1.24)), codoD=V((-.6, .8, .1)), lanza=V((.12, -1, .02)), manoI=V((.30, -.52, 1.30))),
                 golpe=dict(manoD=V((-.06, -1.04, 1.32)), lanza=V((.04, -1, -.04))), hunde=dict(manoD=V((-.06, -1.08, 1.29)), lanza=V((.04, -1, -.08)))),
    'arturo': con(TAJO, base=dict(manoD=V((-.38, -.28, 1.08)), lanza=V((.10, -.62, .76)), escudo=V((.62, -.78, .08)), manoI=V((.40, -.27, 1.14)), codoI=V((.8, .6, -.4))), alza=dict(manoI=V((.22, -.42, 1.28)), escudo=V((.25, -.95, .10))),
                  golpe=dict(manoI=V((.46, -.42, 1.02)), escudo=V((.85, -.5, .1))), carrera=dict(escudo=V((.45, -.88, .08)))),
    'barbanegra': con(TAJO, base=dict(manoD=V((-.44, -.26, 1.04)), lanza=V((-.10, -.66, .70)), manoI=V((.40, -.10, 1.08)), pit=-2), alza=dict(pit=-10)),
    'valquiria': con(TAJO, base=dict(manoD=V((-.46, -.22, 1.20)), lanza=V((.02, -.05, 1)), ala=0, pliega=24), alza=dict(manoD=V((-.44, .20, 1.34)), codoD=V((-.6, .8, .1)), lanza=V((.10, -1, .04)), manoI=V((.26, -.56, 1.32)), ala=26, pliega=4),
                     golpe=dict(manoD=V((-.08, -.92, 1.34)), lanza=V((.05, -1, -.06)), ala=-6, pliega=44), hunde=dict(manoD=V((-.08, -.97, 1.31)), lanza=V((.05, -1, -.09))), carrera=dict(lanza=V((.03, -1, .22)))),
    'wukong': con(TAJO, base=dict(manoD=V((-.24, -.30, 1.02)), codoD=V((-.9, .5, -.2)), codoI=V((.9, .3, -.3)), lanza=V((.72, -.24, .56)), escudo=None, pel=V((0, .02, -.09)), pieI=V((.19, -.20, 0)), pieD=V((-.20, .18, 0))),
                  alza=dict(manoD=V((-.26, .0, 1.40)), lanza=V((.22, .10, .95))), golpe=dict(manoD=V((-.10, -.58, 1.12)), lanza=V((.05, -1, -.06))), hunde=dict(manoD=V((-.08, -.58, 1.02)), lanza=V((.05, -1, -.20))), carrera=dict(manoD=V((-.22, -.56, 1.14)), lanza=V((.74, -.42, .42)))),
    # arma el brazo detrás de la cabeza y arroja el rayo
    # el rayo tiene dos puntas y se empuña como una jabalina: con la mano atrás el pulgar mira a la espalda, así la muñeca no se da la vuelta al lanzar
    'zeus': dict(base=dict(pel=V((0, .01, -.02)), pyaw=-14, yaw=8, hyaw=6, hpit=-3, manoD=V((-.42, -.29, 1.06)), codoD=V((-.45, .8, -.3)), lanza=V((-.16, -.40, .90)), escudo=None, manoI=V((.37, -.08, .88)), codoI=V((.5, .85, -.1)), garra=.45),
                 alza=dict(pel=V((0, .08, -.06)), pyaw=-32, yaw=-22, pit=-8, hyaw=2, manoD=V((-.56, .20, 1.86)), codoD=V((-1, .25, .1)), lanza=V((-.10, 1, .06)), manoI=V((.20, -.60, 1.44)), codoI=V((.6, .5, -.6)), pieI=V((.14, -.28, .05)), talI=-14),
                 golpe=dict(pel=V((0, -.26, -.12)), pyaw=8, ppit=6, yaw=24, pit=12, hyaw=0, hpit=4, manoD=V((-.12, -.84, 1.40)), codoD=V((-.8, .2, -.6)), lanza=V((.05, -.30, .95)), manoI=V((.50, -.06, 1.06)), codoI=V((.3, .9, -.05)), pieI=V((.14, -.52, 0)), talD=28), hunde=dict(manoD=V((-.10, -.80, 1.20)))),
}
# los demás comparten postura según lo que lleven en las manos
ESCUDO = {f: {k: ESTILOS['arturo'][f][k] for k in ('manoI', 'codoI', 'escudo') if k in ESTILOS['arturo'][f]} for f in ('base', 'alza', 'golpe', 'carrera')}
PICA = con(TAJO, base=dict(manoD=V((-.46, -.22, 1.20)), lanza=V((.02, -.05, 1))), alza=dict(manoD=V((-.44, .20, 1.34)), codoD=V((-.6, .8, .1)), lanza=V((.10, -1, .04)), manoI=V((.26, -.56, 1.32))),
           golpe=dict(manoD=V((-.08, -.92, 1.34)), lanza=V((.05, -1, -.06))), hunde=dict(manoD=V((-.08, -.97, 1.31)), lanza=V((.05, -1, -.09))), carrera=dict(lanza=V((.03, -1, .22))))
PUNZA = con(ESTILOS['cesar'], base=LIBRE); HACHA = ESTILOS['barbanegra']; NADA = {f: dict(lanza=None) for f in ('base', 'alza', 'golpe', 'hunde')}
GUJA = con(ESTILOS['wukong'], base=dict(manoD=V((-.28, -.24, 1.00)), lanza=V((.30, -.34, .90)), pel=V((0, .02, -.05)), pieI=V((.16, -.19, 0)), pieD=V((-.18, .17, 0))), alza=dict(manoD=V((-.34, .02, 1.34)), lanza=V((.06, .50, .86))), carrera=dict(manoD=V((-.24, -.50, 1.08)), lanza=V((.62, -.40, .66))))
ESTILOS.update({n: e for e, ns in (
    (con(PICA, **ESCUDO), 'inmortal boudica'), (PICA, 'odin terracota'),
    (ESTILOS['arturo'], 'cid templario viriato cuauhtemoc escudera'), (con(PUNZA, **ESCUDO), 'legionario'), (PUNZA, 'loki'), (HACHA, 'adriano hercules mulan ragnar gilgamesh'), (GUJA, 'tomoe guanyu'),
    (ESTILOS['gengis'], 'jinete'), (ESTILOS['merlin'], 'moctezuma quetzalcoatl'), (ESTILOS['medusa'], 'amaterasu morrigan')) for n in ns.split()})
SABLE = con(HACHA, base=dict(manoD=V((-.40, -.26, 1.02)), lanza=V((.08, -.74, .60)), manoI=V((.27, .10, 1.06)), codoI=V((1, .3, -.1))))
REY = con(HACHA, base=dict(manoD=V((-.36, -.28, 1.06)), lanza=V((.04, -.14, 1)), manoI=V((.36, -.10, 1.08))), carrera=dict(lanza=V((-.06, -.40, .90))))
MAZO = con(HACHA, base=dict(manoD=V((-.33, -.30, 1.20)), lanza=V((-.16, .55, .80)), manoI=V((.36, -.14, 1.06))), carrera=dict(lanza=V((-.10, -.30, .95))))
BASTON = con(SABLE, base=dict(manoD=V((-.42, -.20, 1.02)), lanza=V((-.04, .10, 1))), alza=dict(lanza=V((-.10, -.85, -.45))), golpe=dict(lanza=V((-.08, .98, .14))), hunde=dict(lanza=V((-.16, .86, .44))), carrera=dict(lanza=V((-.05, .55, .80))))
MANDOBLE = ESTILOS['samurai']; LLEVA = lambda e, **k: con(e, base=dict(asta=V((.05, -.12, 1)), manoI=V((.32, -.32, 1.16)), **k))  # la izquierda sostiene un libro o un rollo
FUSIL = con(PICA, base=dict(manoD=V((-.20, -.28, 1.00)), codoI=V((.9, .3, -.5)), lanza=V((.42, -.22, .86))), alza=dict(manoD=V((-.34, .04, 1.16)), lanza=V((.16, -1, .05))), golpe=dict(manoD=V((-.12, -.50, 1.24)), lanza=V((.04, -1, .02))), hunde=dict(manoD=V((-.12, -.53, 1.23)), lanza=V((.04, -1, 0))), carrera=dict(lanza=V((.50, -.45, .70))))
APUNTA = dict(pel=V((0, .02, -.05)), pyaw=-30, yaw=-14, pit=2, hyaw=2, hpit=6, manoD=V((-.10, -.24, 1.42)), codoD=V((-.9, .4, -.3)), codoI=V((.6, 0, -.9)), lanza=V((.02, -1, .01)), pieI=V((.10, -.28, 0)), pieD=V((-.13, .18, 0)))
CETRO = con(CONJURO, base=dict(manoD=V((-.40, -.30, 1.14)), lanza=V((.06, -.16, 1)), **LIBRE, garra=.35))
MANOS = con(ESTILOS['medusa'], base=dict(manoD=V((-.32, -.34, 1.14)), manoI=V((.32, -.36, 1.16)), hpit=2))
ESTILOS.update({n: e for e, ns in (
    (con(PICA, **ESCUDO), 'mirmidon teutonico'), (PICA, 'almogavar constantino tariq cuchulainn'), (LLEVA(PICA), 'ciro'), (ESTILOS['arturo'], 'pelayo vercingetorix nevski almanzor'),
    (REY, 'trajano carlomagno enrique napoleon batu'), (SABLE, 'grant belisario pedro nelson barbarroja mehmed wellington'), (HACHA, 'molay chingshih hospitalario'), (LLEVA(HACHA), 'matasanos'),
    (MAZO, 'rostam ilia enkidu ricardo marduk'), (PUNZA, 'dartagnan grace'), (LLEVA(PUNZA), 'suntzu'), (BASTON, 'luis'), (MANDOBLE, 'godofredo varego lincoln'), (FUSIL, 'brigada jenizaro'), (ESTILOS['gengis'], 'subotai'),
    (ESTILOS['merlin'], 'huitzilopochtli'), (CETRO, 'soliman tezcatlipoca jerjes hammurabi teodora ivan catalina tudor abderraman tubman'),
    (LLEVA(CETRO), 'justiniano enheduanna ana wallada'), (LLEVA(ESTILOS['merlin']), 'hildegarda'), (MANOS, 'anahita nuwa rasputin nightingale derviche'), (LLEVA(MANOS), 'richelieu averroes')) for n in ns.split()})
ESTILOS.update({
    'bonny': con(HACHA, base=dict(manoI=V((.34, -.36, 1.12)), asta=V((.05, -.10, 1))), alza=dict(asta=V((.05, -.10, 1))), golpe=dict(asta=V((.05, .10, 1)))),
    'musashi': con(TAJO, base=dict(manoD=V((-.38, -.34, 1.06)), lanza=V((.14, -.72, .62)), manoI=V((.38, -.36, 1.10)), codoI=V((.8, .6, -.2)), asta=V((-.12, -.66, .70))), alza=dict(manoI=V((.30, -.46, 1.34)), asta=V((-.55, -.45, .62))), golpe=dict(manoI=V((.48, -.10, 1.10)), asta=V((.30, -.60, .66))), carrera=dict(asta=V((-.10, -.62, .78)))),
    'momia': con(TAJO, **NADA, carrera=dict(lanza=None)), 'ninja': con(ESTILOS['zeus'], base=dict(manoD=V((-.36, -.34, 1.16)), lanza=V((.10, -.60, .70)), pel=V((0, .02, -.10)))),
    'drake': dict(base=dict(manoD=V((-.32, -.38, 1.12)), codoD=V((-.8, .6, -.4)), lanza=V((.05, -.06, 1)), **LIBRE), alza=dict(pyaw=-24, yaw=-14, pit=-2, hyaw=0, manoD=V((-.18, -.60, 1.50)), codoD=V((-.9, .3, -.3)), lanza=V((.05, .02, 1)), manoI=V((.42, .06, 1.06))),
                 golpe=dict(pyaw=-24, yaw=-14, pit=-2, hyaw=0, manoD=V((-.18, -.62, 1.50)), codoD=V((-.9, .3, -.3)), lanza=V((.05, .02, 1)), manoI=V((.42, .06, 1.06))), hunde=dict(pit=-10, manoD=V((-.20, -.42, 1.66)), lanza=V((.05, .50, .86)))),
})
# Zeus: el rayo derecho en el puño y el otro brazo caído; al lanzar, el rayo va tendido sobre el hombro y la mano abierta señala al blanco. Va después del ninja, que parte de su postura de antes
ESTILOS['zeus'] = con(ESTILOS['zeus'], base=dict(manoD=V((-.40, -.34, 1.10)), codoD=V((-.45, .8, -.5)), lanza=V((-.05, -.06, 1)), manoI=V((.36, -.06, .84)), codoI=V((.4, .9, -.1)), garra=.30, pieI=V((.17, -.09, 0)), pieD=V((-.17, .07, 0))),
                      alza=dict(manoI=V((.16, -.66, 1.50)), codoI=V((.7, .4, -.6)), garra=.1, pieI=V((.16, -.34, .04)), pieD=V((-.17, .24, 0))),
                      golpe=dict(lanza=V((.05, .62, .78)), manoI=V((.44, .10, 1.02)), pieI=V((.16, -.52, 0))), hunde=dict(lanza=V((.05, .45, .89))))
# la clava al hombro y el otro brazo caído; sus golpes, junto al `ataque`
ESTILOS['hercules'] = con(TAJO, base=dict(pel=V((0, .01, -.055)), pyaw=-10, yaw=4, hyaw=6, hpit=0, junta=0, sep=-.135, garraD=1, garraI=.35, manoD=V((-.34, -.29, 1.58)), codoD=V((-.35, .25, -1)), lanza=V((-.07, .86, .50)), manoI=V((.40, -.10, .92)), codoI=V((.5, .85, -.1)), asta=V((.05, -1, .15)), pieI=V((.20, -.14, 0)), pieD=V((-.21, .12, 0)), pieDy=-36))
# erguida, con la lanza plantada y el escudo al costado; clava la lanza desde la cadera
ESTILOS['atenea'] = con(PICA, base=dict(pel=V((0, .01, -.02)), pyaw=-14, yaw=8, hyaw=6, hpit=-2, manoD=V((-.43, -.30, 1.23)), codoD=V((-.6, .7, -.5)), lanza=V((.02, -.02, 1)), manoI=V((.31, -.27, 1.19)), codoI=V((.45, .9, -.4)), escudo=V((.62, -.78, .08)), pieI=V((.115, -.14, 0)), pieD=V((-.13, .11, 0)), pieDy=-34),
    alza=dict(manoD=V((-.42, .10, .92)), codoD=V((-.4, 1, -.1)), lanza=V((.10, -1, .10)), manoI=V((.20, -.52, 1.28)), codoI=V((.9, .2, -.4)), escudo=V((.20, -.97, .10))),
    golpe=dict(manoD=V((-.16, -.80, 1.10)), codoD=V((-1, .1, .5)), lanza=V((.04, -1, .04)), manoI=V((.48, -.14, 1.10)), codoI=V((.4, .9, -.2)), escudo=V((.88, -.45, .1))), hunde=dict(manoD=V((-.15, -.86, 1.09))), carrera=dict(lanza=V((.02, -1, .34))))
# plantado como un muro, con la lanza en el suelo y el escudo por delante; carga el brazo atrás sin descubrirse y clava con todo el cuerpo
ESTILOS['leonidas'] = con(PICA, base=dict(pel=V((0, .01, -.03)), pyaw=-12, yaw=6, hyaw=6, hpit=2, manoD=V((-.46, -.32, 1.24)), codoD=V((-.6, .7, -.5)), lanza=V((.02, -.02, 1)), manoI=V((.22, -.36, 1.16)), codoI=V((.6, .8, -.4)), escudo=V((.34, -.93, .06)), pieI=V((.155, -.15, 0)), pieD=V((-.165, .12, 0)), pieDy=-36),
    alza=dict(pel=V((0, .10, -.13)), pyaw=-34, yaw=-16, pit=4, hyaw=4, hpit=6, manoD=V((-.40, .12, .98)), codoD=V((-.4, 1, -.1)), lanza=V((.10, -1, .06)), manoI=V((.14, -.54, 1.26)), codoI=V((.9, .3, -.4)), escudo=V((.12, -.98, .08))),
    golpe=dict(pel=V((0, -.42, -.24)), manoD=V((-.24, -.78, .99)), codoD=V((-1, .3, .2)), lanza=V((.04, -1, .03)), manoI=V((.32, -.58, 1.14)), codoI=V((.8, .6, -.3)), escudo=V((.52, -.85, .08))), hunde=dict(pel=V((0, -.46, -.255)), manoD=V((-.23, -.85, .98))), carrera=dict(lanza=V((.16, -1, .30)), escudo=V((.30, -.95, .06))))
# seco y muy tieso, con la lanza en la mano y la adarga al costado; se la mete bajo el brazo, en ristre, y se tira a fondo dando voces
ESTILOS['quijote'] = con(PICA, base=dict(boca=.12, pel=V((0, .01, -.02)), pyaw=-14, yaw=8, pit=-3, hyaw=6, hpit=0, manoD=V((-.45, -.30, 1.14)), codoD=V((-.6, .8, -.4)), lanza=V((-.05, -.20, 1)), manoI=V((.36, -.24, 1.12)), codoI=V((.5, .9, -.3)), escudo=V((.66, -.74, .08)), pieI=V((.135, -.15, 0)), pieD=V((-.15, .12, 0)), pieDy=-36),
    alza=dict(boca=.35, pel=V((0, .11, -.13)), pyaw=-34, yaw=-16, pit=5, hyaw=4, hpit=2, manoD=V((-.41, .12, .97)), codoD=V((-.4, 1, -.1)), lanza=V((.10, -1, .06)), manoI=V((.20, -.50, 1.24)), codoI=V((.9, .3, -.4)), escudo=V((.24, -.96, .08))),
    golpe=dict(boca=1, pel=V((0, -.42, -.23)), manoD=V((-.25, -.77, 1.0)), codoD=V((-1, .3, .35)), lanza=V((.04, -1, .05)), manoI=V((.42, -.36, 1.12)), codoI=V((.7, .8, -.3)), escudo=V((.80, -.58, .08))), hunde=dict(boca=1, pel=V((0, -.46, -.245)), manoD=V((-.24, -.84, .99))), carrera=dict(boca=.5, lanza=V((.10, -1, .24)), escudo=V((.45, -.88, .06))))
# en posición de firmes, con la pica plantada y el puño en el cinto; la cala con las dos manos y se tira a fondo de perfil, como en las vistas
CALADA = dict(junta=1, sep=.95, resbala=1.1, pyaw=-42, yaw=-22, hyaw=0, codoD=V((.5, .9, -.35)), codoI=V((.7, .3, -.7)), lanza=V((.05, -1, .02)), pieDy=-66)
ESTILOS['tercio'] = dict(base=dict(pel=V((0, .01, -.015)), pyaw=-8, yaw=4, hyaw=5, hpit=1, manoD=V((-.42, -.25, 1.33)), codoD=V((-.65, .7, -.5)), lanza=V((0, 0, 1)), escudo=None, junta=0, sep=.6, resbala=0,
        manoI=V((.17, -.25, 1.11)), codoI=V((.95, .4, -.1)), asta=V((.10, -.25, 1)), pieI=V((.125, -.11, 0)), pieD=V((-.14, .09, 0)), pieDy=-30),
    alza=dict(CALADA, pel=V((0, .12, -.13)), ppit=0, pit=2, rol=0, hpit=4, manoD=V((-.27, .30, 1.20)), pieI=V((.13, -.26, .05)), pieD=V((-.15, .24, 0)), talI=-14),
    golpe=dict(CALADA, pel=V((0, -.40, -.30)), ppit=4, pit=8, rol=0, hpit=4, manoD=V((-.24, -.13, 1.20)), pieI=V((.13, -.80, 0)), pieIy=4, pieD=V((-.16, .30, 0)), talD=26), hunde=dict(pel=V((0, -.44, -.315)), manoD=V((-.24, -.18, 1.19))), carrera={})
ESTILOS['isis'] = con(CONJURO, base=dict(pel=V((0, .02, -.02)), pyaw=-8, yaw=2, hpit=-2, manoD=V((-.42, -.30, 1.06)), codoD=V((-.5, .8, -.4)), lanza=V((.02, -.02, 1)), escudo=None, manoI=V((.32, -.36, 1.12)), codoI=V((.6, .8, -.3)), pieI=V((.105, -.11, 0)), pieD=V((-.12, .08, 0)), pieDy=-28, garra=.45),
    alza=dict(pyaw=-14, yaw=-8, manoD=V((-.42, -.26, 1.34)), codoD=V((-.6, .7, -.5)), lanza=V((-.02, .10, 1)), manoI=V((.34, -.30, 1.30))),
    golpe=dict(pel=V((0, -.16, -.08)), yaw=14, manoD=V((-.24, -.72, 1.36)), codoD=V((-.6, .4, -.7)), lanza=V((.03, -.46, .89)), manoI=V((.44, -.10, 1.10)), codoI=V((.6, .8, -.3)), pieI=V((.12, -.36, 0))), hunde=dict(manoD=V((-.24, -.75, 1.34)), lanza=V((.03, -.50, .87))),
    carrera=dict(lanza=V((.06, -.56, .83))))
# de perfil al rival, con el arco vertical en la izquierda; saca la flecha del carcaj, la monta, tensa hasta la mejilla y suelta
TIRA = dict(pel=V((0, .02, -.05)), pyaw=-46, yaw=-26, hyaw=2, pieI=V((.10, -.26, 0)), pieIy=-4, pieD=V((-.13, .22, 0)), pieDy=-70, garra=.9)
SACA = dict(TIRA, pyaw=-20, yaw=-10, manoI=V((.28, -.46, 1.18)), codoI=V((.8, .5, -.4)), asta=V((.16, -.12, 1)), manoD=V((-.13, .20, 1.80)), codoD=V((-.6, -.8, .3)), hpit=4, garra=.6)
MONTA = dict(TIRA, coge=1, manoI=V((.08, -.62, 1.40)), codoI=V((.8, .5, -.4)), asta=V((.10, -.02, 1)), manoD=V((-.09, -.24, 1.42)), codoD=V((-.9, .1, .1)))
TENSA = dict(TIRA, coge=1, tensa=1, manoI=V((.05, -.72, 1.56)), codoI=V((.8, .3, -.5)), asta=V((.08, 0, 1)), manoD=V((-.16, .12, 1.61)), codoD=V((-.5, .9, .15)))
SUELTA = dict(TENSA, tensa=0, sale=0, garra=.25, manoD=V((-.26, .26, 1.58)))
ESTILOS['arquero'] = dict(base=dict(lanza=None, escudo=None, garra=.45, pel=V((0, .02, -.03)), pyaw=-14, yaw=8, hyaw=6, manoD=V((-.36, -.12, 1.00)), codoD=V((-.6, .8, -.2)), manoI=V((.40, -.27, 1.10)), codoI=V((.7, .7, -.3)), asta=V((.10, -.10, 1)), pieI=V((.125, -.14, 0)), pieD=V((-.14, .11, 0)), pieDy=-34,
    tensa=0, coge=0, sale=1), alza=TENSA, golpe=SUELTA, hunde={})
# altiva: el peso en la pierna de atrás, la cadera fuera, la barbilla alta, el arco bajo en la izquierda y la derecha caída. La flecha es de luz: nace en la mano
ESTILOS['ishtar'] = dict(base=dict(lanza=None, escudo=None, garra=.22, garraD=.22, garraI=1, ala=0, pliega=0, abre=0, tensa=0, coge=1, sale=0, carga=1, pel=V((-.048, .02, -.016)), pyaw=-30, prol=9, yaw=16, rol=-6, hyaw=5, hpit=-5, hrol=4, pit=-2, manoD=V((-.335, .02, .85)), codoD=V((-.5, .85, -.1)),
        manoI=V((.375, -.17, .98)), codoI=V((.6, .85, -.2)), asta=V((.10, -.42, .90)), pieI=V((.075, -.20, 0)), pieIy=8, talI=8, pieD=V((-.115, .10, 0)), pieDy=-48),
    alza=dict(TENSA, sale=1, garraD=.85), golpe=dict(SUELTA, garraD=.12), hunde={})
ESTILOS['ramses'] = con(ESTILOS['arquero'], base=dict(carga=0, pyaw=-10, manoD=V((-.40, -.14, 1.02)), pieI=V((.135, -.15, 0)), pieD=V((-.15, .12, 0))))
ESTILOS['momia'] = con(ESTILOS['momia'], base=dict(manoD=V((-.32, -.46, 1.22)), manoI=V((.34, -.40, 1.16)), garra=.45))
ESTILOS['khutulun'] = con(ESTILOS['momia'], base=dict(pel=V((0, .02, -.10)), pieI=V((.19, -.22, 0)), pieD=V((-.20, .18, 0)), garra=.8))
# al acecho: encorvada, con los brazos caídos por delante y las manos medio abiertas
ESTILOS['momia'] = con(ESTILOS['momia'], base=dict(pel=V((0, .02, -.09)), pit=12, hpit=4, manoD=V((-.36, -.34, 1.00)), manoI=V((.34, -.40, 1.06)), codoD=V((-.9, .6, -.1)), codoI=V((.9, .6, -.1)), garra=.35))
ESTILOS['nightingale'] = con(ESTILOS['nightingale'], base=dict(lanza=V((.10, -.20, 1))), alza=dict(lanza=V((.10, -.20, 1))), golpe=dict(lanza=V((.10, -.50, .8))), hunde=dict(lanza=V((.10, -.50, .8))))
ESTILOS['sherman'] = ESTILOS['drake']
# el fusil al hombro y la izquierda en el tirante, como en las vistas; dispara rodilla en tierra
ESTILOS['marine'] = dict(base=dict(pel=V((0, .01, -.02)), pyaw=-6, yaw=3, hyaw=4, hpit=0, escudo=None, colgado=0, suelta=0, sosten=0, manoD=V((-.155, -.27, 1.33)), codoD=V((-.75, .15, -.75)), lanza=V((0, 0, 1)), canon=V((-.24, .62, .75)), lomo=V((-.10, -.70, .70)),
        manoI=V((.105, -.225, 1.26)), codoI=V((1, .35, -.25)), asta=V((-.10, -.10, 1)), pieI=V((.155, -.11, 0)), pieIy=12, pieD=V((-.165, .09, 0)), pieDy=-30),
    alza={}, golpe={}, hunde={}, carrera=dict(brazoD=None, brazoI=None, sosten=1, manoD=V((-.17, -.30, 1.06)), codoD=V((-.8, .6, -.3)), codoI=V((.8, .2, -.6)), canon=V((.62, -.30, .72)), lomo=V((-.5, -.7, .3))))
# la remachadora baja en la derecha y el puño izquierdo en la cadera; para disparar la encara con las dos manos, en zancada
ESTILOS['rosie'] = dict(base=dict(pel=V((-.012, .01, -.016)), pyaw=-10, prol=2, yaw=4, ppit=0, pit=-3, hyaw=6, hpit=0, escudo=None, colgado=0, suelta=0, sosten=0, garraD=1, garraI=.9, manoD=V((-.345, -.20, 1.12)), codoD=V((-.6, .85, -.1)), lanza=V((0, 0, 1)), dedosD=V((0, -.6, -.8)), canon=V((.06, -.80, -.55)), lomo=V((0, -.5, .85)),
        manoI=V((.205, -.105, 1.155)), codoI=V((1, .45, -.05)), asta=V((.10, -.35, 1)), dedosI=V((-1, -.45, -.30)), pieI=V((.165, -.12, 0)), pieIy=16, pieD=V((-.155, .07, 0)), pieDy=-26),
    alza={}, golpe={}, hunde={}, carrera=dict(brazoD=None, brazoI=None, sosten=1, garraI=.6, manoD=V((-.17, -.30, 1.10)), codoD=V((-.8, .6, -.3)), codoI=V((.8, .2, -.6)), canon=V((.50, -.70, .45)), lomo=V((-.3, .4, .85))))
# --- Iwo Jima. El asta gira sobre su pie, por delante del marine y a su izquierda; cada uno la coge por donde le pasa. El pie y el giro van en el hueso «mastil»
PIE_ASTA, FRENA, LEJOS, TIRONES = V((.25, -.95, .02)), .45, .95, (2.35, 3.18)  # LEJOS: metros que avanza él desde que la recoge hasta que queda alzada; TIRONES: segundos en los que empieza cada uno
IZADO = [(0, 3.), (1.28, 3.), (1.42, 5.), (1.80, 22.), (2.12, 18.), (2.35, 18.5), (2.90, 42.), (3.12, 39.), (3.22, 39.4), (3.78, 62.), (4.0, 60.)]  # segundo y grados sobre el suelo: él solo no puede con ella, y entre todos la suben en dos tirones, cediendo un poco tras cada uno
# plantado, con el martillo y las tenazas en alto; descarga el martillo desde encima del hombro
ESTILOS['hefesto'] = con(TAJO, base=dict(pel=V((0, .01, -.03)), pyaw=-10, yaw=6, hyaw=6, hpit=3, manoD=V((-.42, -.32, 1.12)), codoD=V((-.55, .85, -.2)), lanza=V((.03, -.08, 1)), escudo=None, manoI=V((.42, -.32, 1.10)), codoI=V((.55, .85, -.2)), asta=V((-.02, -.10, 1)), pieI=V((.18, -.13, 0)), pieD=V((-.19, .12, 0)), pieDy=-34),
    alza=dict(manoD=V((-.40, -.08, 1.66)), codoD=V((-.95, .3, -.1)), lanza=V((.02, .18, .98)), manoI=V((.18, -.72, 1.14)), codoI=V((.9, .3, -.4))),
    golpe=dict(manoD=V((-.12, -1.02, 1.08)), codoD=V((-.95, .3, .1)), lanza=V((.06, -.68, .72)), manoI=V((.52, -.42, .98)), codoI=V((.6, .8, -.2))), hunde=dict(manoD=V((-.10, -1.00, .96)), lanza=V((.06, -.86, .50))))
# el peso en una pierna, la cadera ladeada con la mano encima y el otro brazo caído; se recoge sobre su izquierda y lanza esa mano abierta, con la derecha atrás y baja
ESTILOS['medusa'] = dict(base=dict(lanza=None, escudo=None, asta=None, garra=.22, pel=V((-.035, .02, -.012)), pyaw=-16, prol=7, yaw=12, rol=-4, hyaw=6, hpit=6, hrol=5, manoD=V((-.275, -.03, 1.10)), codoD=V((-1, .55, .1)), manoI=V((.335, -.05, .84)), codoI=V((.5, .85, -.1)), pieI=V((.075, -.20, 0)), pieIy=14, talI=10, pieD=V((-.105, .08, 0)), pieDy=-30),
    alza=dict(pel=V((0, .09, -.06)), pyaw=8, yaw=12, pit=-5, hyaw=0, hpit=4, garra=.75, manoI=V((.47, -.30, 1.30)), codoI=V((.9, .4, -.3)), manoD=V((-.44, -.24, 1.12)), codoD=V((-.7, .7, -.2)), pieI=V((.12, -.20, .04)), talI=-10),
    golpe=dict(pel=V((0, -.26, -.13)), pyaw=-26, ppit=5, yaw=-14, pit=9, hyaw=0, hpit=-2, garra=.10, manoI=V((.08, -.92, 1.42)), codoI=V((.8, .1, -.6)), manoD=V((-.52, .10, 1.00)), codoD=V((-.5, .9, .2)), pieI=V((.13, -.52, 0)), pieIy=4, talD=26), hunde=dict(pel=V((0, -.28, -.14)), manoI=V((.07, -.95, 1.40))))
# plantado con las piernas abiertas, la fusta en la derecha y el puño izquierdo en la cadera; desenfunda y dispara a una mano, de medio lado
ESTILOS['patton'] = dict(base=dict(pel=V((0, .01, -.02)), pyaw=-5, yaw=2, ppit=0, pit=-3, hyaw=3, hpit=0, empuña=0, pasa=0, senala=0, garraI=1, manoD=V((-.43, -.10, .95)), codoD=V((-.7, .8, -.2)), lanza=V((.25, -1, 0)), dedosD=V((-.12, -.10, -1)), escudo=None,
                             manoI=V((.255, -.20, 1.13)), codoI=V((1, .55, -.05)), asta=V((.10, -.35, 1)), dedosI=V((-1, -.45, -.30)), pieI=V((.19, -.09, 0)), pieIy=14, pieD=V((-.19, .08, 0)), pieDy=-30),
                         alza={}, golpe={}, hunde={}, carrera={})
# con la mano izquierda a la espalda, como en las vistas, y la derecha caída y vacía: carga saca la Colt del bolsillo (1) o la esconde (0)
ESTILOS['eisenhower'] = dict(base=dict(pel=V((0, .01, -.012)), pyaw=-8, yaw=3, ppit=0, pit=-2, hyaw=5, hpit=1, escudo=None, carga=0, garraD=.35, garraI=.25, manoD=V((-.345, -.05, .86)), codoD=V((-.6, .85, -.1)), lanza=V((.15, -1, .05)), dedosD=V((.04, -.10, -1)),
                                     espalda=1, manoI=V((-.02, .145, 1.13)), codoI=V((1, .75, -.1)), asta=V((-.05, -.10, 1)), dedosI=V((-1, -.40, .05)), pieI=V((.15, -.10, 0)), pieIy=12, pieD=V((-.155, .07, 0)), pieDy=-28),
                             alza={}, golpe={}, hunde={}, carrera=dict(lanza=None, asta=None))
# plantado como en las vistas, con el puño izquierdo en la cadera; la Colt la lleva y la dispara como Eisenhower
ESTILOS['macarthur'] = con(ESTILOS['eisenhower'], base=dict(senala=0, espalda=0, garraI=1, manoI=V((.196, -.12, 1.09)), codoI=V((1, .55, -.05)), asta=V((.10, -.35, 1)), dedosI=V((-1, -.45, -.30)), pieI=V((.17, -.10, 0)), pieD=V((-.175, .07, 0))))
# el mapa enrollado en la izquierda, contra el cinto, y la derecha caída y vacía: calza baja las gafas de la frente (0) a los ojos (1) e indice estira el dedo para señalar
ESTILOS['baronrojo'] = dict(base=dict(pel=V((0, .01, -.012)), pyaw=-8, yaw=3, ppit=0, pit=-2, hyaw=5, hpit=0, escudo=None, calza=0, indice=0, garraD=.35, manoD=V((-.40, -.06, .87)), codoD=V((-.7, .8, -.1)), lanza=V((.15, -1, .05)), dedosD=V((-.02, -.12, -1)),
                                    manoI=V((.225, -.255, 1.105)), codoI=V((1, .55, -.15)), asta=V((.30, -.16, 1)), dedosI=V((-1, -.40, -.10)), pieI=V((.17, -.10, 0)), pieIy=14, pieD=V((-.17, .07, 0)), pieDy=-30),
                            alza={}, golpe={}, hunde={}, carrera=dict(lanza=None, manoI=V((.24, -.27, 1.13)), brazoI=None))
# Blas de Lezo tenía el brazo derecho inmóvil: descansa siempre en el pomo de la espada, y todo lo hace con el izquierdo, que cuelga con la pistola
ESTILOS['lezo'] = dict(base=dict(pel=V((0, .01, -.012)), pyaw=-6, yaw=2, ppit=0, pit=-2, hyaw=4, hpit=0, escudo=None, garraD=.42, garraI=1, pomo=1, ase=0, saca=0, guarda=0, blande=0, apunta=0, pistola=1, ladea=0, abre=0,
                               manoD=V((-.40, -.07, .84)), codoD=V((-.75, .8, -.1)), lanza=V((.20, -1, 0)), dedosD=V((-.06, -.14, -1)), manoI=V((.42, -.07, .86)), codoI=V((.6, .85, -.1)), asta=V((-.10, -1, .15)), dedosI=V((.10, -.18, -1)), pieI=V((.17, -.08, 0)), pieIy=8, pieD=V((-.17, .07, 0)), pieDy=-28),
                         alza={}, golpe={}, hunde={}, carrera=dict(brazoD=None, ladea=12))
# la palma sobre el pomo de la espada envainada, el codo atrás y pegado, y el otro brazo caído; desenvaina, arma el golpe por encima del hombro y taja en diagonal
FUERA = dict(funda=0, pomo=0, vuelca=1, saca=.5, ladea=4, abre=4, garraD=1)
ESTILOS['artemisia'] = dict(base=dict(pel=V((0, .01, -.012)), pyaw=-10, yaw=4, hyaw=6, hpit=0, escudo=None, asta=None, garra=.25, garraD=.5, funda=1, pomo=1, vuelca=0, apunta=0, saca=0, ladea=0, abre=0, manoD=V((-.24, -.16, 1.05)), codoD=V((-.35, 1, -.1)), lanza=V((.10, -.70, .70)), manoI=V((.335, -.03, .84)), codoI=V((.45, .9, -.1)), pieI=V((.135, -.09, 0)), pieD=V((-.145, .07, 0)), pieDy=-30),
    alza=dict(**FUERA, manoD=V((-.36, .04, 1.78)), codoD=V((-.95, .3, .1)), lanza=V((.02, .70, .70)), manoI=V((.26, -.56, 1.30)), codoI=V((.8, .4, -.5))),
    golpe=dict(**FUERA, manoD=V((-.04, -1.06, .98)), codoD=V((-.6, .2, -.8)), lanza=V((.30, -.94, -.10)), manoI=V((.50, .10, 1.06)), codoI=V((.4, .9, -.1))),
    hunde=dict(manoD=V((.14, -.90, .82)), lanza=V((.62, -.72, -.36))), carrera=dict(brazoD=None, ladea=20, abre=6))
# la bengala ante el pecho y la izquierda caída junto al cuerpo, que sobre el pomo el codo atravesaba la capa; para la estocada se la mete en el cinto y desenvaina
ACERO = dict(FUERA, lleva=0, saca=.6)
ESTILOS['capitan'] = dict(base=dict(pel=V((.01, .01, .016)), pyaw=-6, yaw=3, hyaw=4, hpit=0, escudo=None, garra=.35, garraD=1, funda=1, pomo=0, vuelca=1, apunta=0, saca=0, ladea=0, abre=0, lleva=1, resbala_b=0, mete=0, posa=0,
        manoD=V((-.17, -.37, 1.24)), codoD=V((-.8, .5, -.4)), lanza=V((0, -.04, 1)), manoI=V((.40, -.08, .82)), codoI=V((.8, .5, 0)), asta=V((.05, -1, .10)), pieI=V((.15, -.10, 0)), pieIy=14, pieD=V((-.16, .07, 0)), pieDy=-30),
    alza=dict(**ACERO, pel=V((0, .11, -.13)), pyaw=-32, yaw=-16, manoD=V((-.42, .16, 1.22)), codoD=V((-.6, .8, .1)), lanza=V((.10, -1, .05)), apunta=1, manoI=V((.24, -.56, 1.30)), codoI=V((.8, .4, -.5)), asta=V((.2, -.2, 1)), garra=.3),
    golpe=dict(**ACERO, pel=V((0, -.46, -.29)), pyaw=14, ppit=6, yaw=22, pit=8, hpit=0, manoD=V((-.12, -1.26, 1.32)), codoD=V((-.6, .3, -.8)), lanza=V((.05, -1, .06)), apunta=1, manoI=V((.58, .22, 1.08)), codoI=V((.4, .9, -.1)), asta=V((.2, -.75, .6)), garra=.15, pieI=V((.15, -.80, 0)), pieD=V((-.20, .30, 0)), talD=22),
    hunde=dict(pel=V((0, -.50, -.31)), manoD=V((-.12, -1.30, 1.31))), carrera=dict(ACERO, ladea=20, abre=6, garra=.6, lanza=V((.10, -.80, .35))))
# muy tieso, con la palma sobre el pomo del sable envainado y plantado ante él, como en las vistas; para pelear se lleva la vaina a la cadera con la izquierda, que ya no la suelta
CADERA = dict(cadera=1, coge=1, vuelca=1, vpos=V((.09, -.33, 1.14)), veje=V((.50, .72, -.42)), vfilo=V((.70, -.60, .30)), garraD=1, garraI=1, codoI=V((1, .35, .1)))
BLANDE = dict(CADERA, funda=0, ase=0, saca=.42)
ESTILOS['guillermo'] = dict(base=dict(pel=V((0, .015, -.008)), pyaw=-6, yaw=2, ppit=0, pit=-4, hyaw=4, hpit=-3, escudo=None, senala=0, garraD=.62, garraI=.28, funda=1, ase=1, vuelca=0, saca=0, coge=0, cadera=0, apunta=0, vpos=V((-.215, -.30, .955)), veje=V((-.03, -.10, -1)), vfilo=V((-1, -.35, 0)),
        manoD=V((-.21, -.29, 1.06)), codoD=V((-1, .35, .1)), lanza=V((.90, -.30, .05)), manoI=V((.36, -.05, .84)), codoI=V((.6, .85, -.1)), asta=V((-.05, -1, .12)), dedosI=V((.06, -.12, -1)), pieI=V((.15, -.10, 0)), pieIy=14, pieD=V((-.15, .06, 0)), pieDy=-26),
    alza=dict(**BLANDE, manoD=V((-.36, .04, 1.78)), codoD=V((-.95, .3, .1)), lanza=V((.02, .70, .70))),
    golpe=dict(**BLANDE, manoD=V((-.04, -1.06, .98)), codoD=V((-.6, .2, -.8)), lanza=V((.30, -.94, -.10))),
    hunde=dict(manoD=V((.14, -.90, .82)), lanza=V((.62, -.72, -.36))), carrera=dict(**BLANDE, brazoI=None))
# el arcabuz cruzado ante el pecho, con las dos manos; `panza` es hacia dónde mira el disparador
ESTILOS['arcabucero'] = dict(base=dict(pel=V((0, .01, -.015)), pyaw=-6, yaw=3, hyaw=4, hpit=1, escudo=None, junta=1, sep=.46, panza=V((0, 0, -1)), manoD=V((-.13, -.33, 1.03)), codoD=V((-1, .5, -.1)), lanza=V((.72, -.10, .68)), manoI=V((.2, -.3, 1.3)), codoI=V((1, .3, -.5)), asta=V((.7, 0, .7)),
        pieI=V((.14, -.09, 0)), pieD=V((-.14, .08, 0)), pieDy=-28), alza={}, golpe={}, hunde={})
# erguido, con la palma sobre el puño del bastón, plantado a su lado; AGARRA es el bastón cogido por la caña, con el puño por delante
AGARRA = dict(resbala=.36, garraD=1, dedosD=V((.3, -1, -.1)))
ESTILOS['federico'] = dict(base=dict(pel=V((0, .01, -.012)), pyaw=-10, yaw=4, pit=-2, hyaw=6, hpit=0, escudo=None, resbala=0, vara=V((0, 0, 1)), garraD=.55, garraI=.3, manoD=V((-.36, -.34, .985)), codoD=V((-.8, .6, -.2)), lanza=V((1, .15, .05)), dedosD=V((.1, -1, -.35)),
        manoI=V((.34, -.03, .84)), codoI=V((.6, .8, 0)), asta=V((.05, -1, .1)), dedosI=V((.03, -.10, -1)), senala=0, pieI=V((.13, -.12, 0)), pieIy=14, pieD=V((-.13, .07, 0)), pieDy=-28),
    alza=dict(AGARRA, pel=V((0, .10, -.09)), pyaw=-34, yaw=-18, pit=-6, rol=-3, hyaw=2, hpit=4, manoD=V((-.42, .08, 1.62)), codoD=V((-.9, .3, -.1)), lanza=V((-.10, .70, .72)), vara=V((-.10, .70, .72)), dedosD=V((.2, -.7, .7)), manoI=V((.28, -.48, 1.26)), codoI=V((.8, .4, -.5)), asta=V((.1, -.1, 1)), dedosI=V((.05, -1, .1)), pieI=V((.145, -.26, .05)), talI=-14),
    golpe=dict(AGARRA, pel=V((0, -.40, -.22)), pyaw=12, ppit=8, yaw=24, pit=14, hyaw=0, hpit=0, manoD=V((-.12, -1.0, 1.30)), codoD=V((-.8, .2, -.5)), lanza=V((.14, -.80, .58)), vara=V((.14, -.90, .34)), dedosD=V((.2, -.8, -.6)), manoI=V((.30, -.36, .97)), codoI=V((.18, 1, -.35)), asta=V((.05, -.45, 1)), dedosI=V((-.05, -1, -.45)), garraI=.85, pieI=V((.14, -.74, 0)), pieIy=4, talD=32, pieD=V((-.17, .20, 0))),
    hunde=dict(pel=V((0, -.43, -.24)), pit=17, manoI=V((.30, -.36, .94)), manoD=V((-.06, -.98, 1.16)), lanza=V((.24, -.86, .40)), vara=V((.24, -.98, .06))),
    carrera=dict(AGARRA, resbala=.30, vara=V((.06, -.86, .50)), lanza=V((.06, -.86, .50)), dedosD=None))
# Bismarck: de pie sobre el sable plantado, con las dos manos en el pomo; ahí la hoja va donde dice «vara». SABLE_B es el sable empuñado, bajo y al costado. natD y natI: 1 con la mano en línea con su antebrazo, 0 con los dedos hacia donde dice «dedos»
SABLE_B = dict(resbala=0, filo=0, natD=1, natI=1, garraD=1, garraI=.45, manoD=V((-.38, -.20, .95)), codoD=V((-.6, .8, -.1)), lanza=V((.06, -.92, .10)), vara=V((.10, -.86, -.36)), manoI=V((.33, -.06, .88)), codoI=V((.6, .85, -.1)), asta=V((.05, -1, .15)))
ESTILOS['bismarck'] = dict(base=dict(pel=V((0, .01, -.012)), pyaw=-4, yaw=2, pit=-2, hyaw=3, hpit=0, escudo=None, resbala=.10, filo=90, natD=0, natI=0, vara=V((0, 0, -1)), garraD=.62, garraI=.42, manoD=V((-.015, -.31, 1.065)), codoD=V((-1, .3, .1)), lanza=V((.80, .42, -.10)), dedosD=V((.5, -.85, -.35)),
        manoI=V((.005, -.34, 1.115)), codoI=V((1, .3, .1)), asta=V((-.82, .40, -.05)), dedosI=V((-.55, -.80, -.30)), pieI=V((.17, -.07, 0)), pieIy=16, pieD=V((-.17, .05, 0)), pieDy=-20),
    alza=dict(SABLE_B, pel=V((-.02, .05, -.10)), pyaw=-26, yaw=-20, pit=-2, rol=-3, hyaw=5, hpit=2, manoD=V((-.46, .04, 1.66)), codoD=V((-.95, .3, -.2)), lanza=V((-.12, .55, .80)), garraI=.35, manoI=V((.25, -.44, 1.12)), codoI=V((.5, .8, -.5)), asta=V((-.2, -.5, .9)), pieI=V((.16, -.34, .04)), talI=-12),
    golpe=dict(SABLE_B, pel=V((0, -.34, -.24)), pyaw=2, ppit=6, yaw=18, pit=13, hyaw=0, hpit=-2, manoD=V((-.16, -1.22, 1.16)), codoD=V((-1, .2, -.1)), lanza=V((.12, -.95, .22)), manoI=V((.40, -.08, .66)), codoI=V((.3, .9, 0)), pieI=V((.18, -.66, 0)), pieIy=8, talD=26, pieD=V((-.20, .26, 0)), pieDy=-46),
    hunde=dict(manoD=V((.16, -1.04, .80)), codoD=V((-.9, .2, 0)), lanza=V((.35, -.80, -.30)), yaw=28, pit=16, manoI=V((.42, -.02, .66))),
    carrera=dict(SABLE_B, dedosD=None))
# el mosquete al hombro derecho, con la boca hacia arriba y atrás, y el otro brazo caído
# Balduino descansa las dos manos en la espada plantada. Plantada la coge con el pulgar hacia el pomo; al alzarla, la voltea en el puño
EMPUNA = lambda *d, **k: dict(junta=0, lanza=V(d), vara=V(d), **k)
ESTILOS['balduino'] = dict(base=dict(pel=V((0, .01, -.012)), pyaw=0, yaw=0, pit=0, hyaw=0, hpit=2, escudo=None, junta=1, sep=.088, garraD=1, garraI=1, vara=V((0, 0, -1)), panza=V((0, -1, 0)), firme=0, manoD=V((-.005, -.34, .955)), codoD=V((-1, .45, -.25)), lanza=V((0, 0, 1)), dedosD=V((1, -.35, -.1)),
        manoI=V((.02, -.34, 1.04)), codoI=V((1, .45, -.25)), asta=V((0, 0, 1)), dedosI=V((-1, -.35, -.1)), abreD=6, abreI=6, pieI=V((.14, -.05, 0)), pieIy=12, pieD=V((-.14, .03, 0)), pieDy=-14),
    alza=dict(EMPUNA(.34, -.86, -.36, panza=V((-.3, -.45, 1))), pel=V((0, -.14, -.17)), pyaw=-30, yaw=-16, pit=4, rol=-2, hyaw=6, hpit=0, manoD=V((-.52, .02, 1.36)), codoD=V((-.8, .7, .2)), dedosD=V((.5, -.6, -.7)), manoI=V((.20, -.80, 1.54)), codoI=V((.7, .2, -.7)), asta=V((-.3, .1, 1)), dedosI=V((0, -1, .25)), garraI=.12, abreD=34, abreI=22, pieI=V((.15, -.52, 0)), pieIy=4, pieD=V((-.18, .17, 0)), pieDy=-52, talD=8),
    golpe=dict(EMPUNA(.16, -.98, -.05, panza=V((0, 0, 1))), pel=V((0, -.30, -.22)), pyaw=8, ppit=6, yaw=22, pit=12, hyaw=0, hpit=0, manoD=V((-.10, -.98, 1.24)), codoD=V((-1, .2, -.3)), dedosD=V((.7, -.7, 0)), manoI=V((.40, -.40, 1.00)), codoI=V((0, .9, -.6)), asta=V((-.1, -.6, .8)), dedosI=V((.3, -.8, -.5)), garraI=.45, abreD=30, abreI=16, pieI=V((.15, -.70, 0)), pieIy=4, talD=32, pieD=V((-.19, .10, 0)), pieDy=-46),
    hunde=dict(EMPUNA(.93, -.34, -.10, panza=V((0, 0, 1))), pel=V((0, -.32, -.24)), pyaw=16, yaw=36, pit=14, hyaw=-14, manoD=V((.24, -.72, 1.10)), codoD=V((-.6, -.3, -.6)), dedosD=V((.9, .1, 0)), manoI=V((.40, -.20, .93)), codoI=V((-.2, .9, -.5)), asta=V((.1, -.6, .8)), dedosI=V((.6, -.5, -.6))),
    carrera=dict(EMPUNA(-.12, -.50, .84, panza=V((-1, 0, 0))), dedosD=None, garraI=.4, abreD=16, abreI=16))
ESTILOS['granadero'] = dict(base=dict(pel=V((0, .01, -.012)), pyaw=-2, yaw=1, hyaw=1, hpit=0, pit=-1, escudo=None, junta=0, sep=.46, panza=V((0, -1, .3)), garraI=.35, manoD=V((-.17, -.27, 1.13)), codoD=V((-.7, .5, -.6)), lanza=V((-.05, .44, .90)), manoI=V((.30, -.02, .84)), codoI=V((.6, .8, 0)), asta=V((.05, -1, .1)), dedosI=V((.03, -.10, -1)),
        pieI=V((.11, -.03, 0)), pieIy=16, pieD=V((-.11, .02, 0)), pieDy=-16), alza={}, golpe={}, hunde={})
# serena, con el cuenco de las ofrendas entre las dos manos. SUELTA son las manos vacías: palmas enfrentadas y dedos hacia delante
ESTILOS['dama'] = dict(base=dict(pel=V((0, .02, -.015)), pyaw=-8, yaw=4, hyaw=5, hpit=2, cuenco=V((0, 0, 0)), aseD=1, aseI=1, abreD=0, abreI=0, garra=.30, indice=0, manoD=V((-.10, -.27, 1.12)), codoD=V((-.35, .6, -.7)), lanza=V((.10, -.10, 1)), dedosD=V((1, -.25, -.12)), escudo=None,
        manoI=V((.10, -.27, 1.12)), codoI=V((.35, .6, -.7)), asta=V((-.10, -.10, 1)), dedosI=V((-1, -.25, -.12)), pieI=V((.105, -.11, 0)), pieD=V((-.12, .08, 0)), pieDy=-26),
    alza=dict(pel=V((0, .06, -.02)), pit=-9, hpit=-6, cuenco=V((0, -.05, .34))), golpe=dict(pel=V((0, -.10, -.10)), pit=20, cuenco=V((0, -.16, -.06))), hunde={})
# Agustina: plantada de frente, con el sable bajo y abierto; no lleva vaina, y `funda` es el sable metido en la faja mientras maneja el cañón
ENSABLE = dict(funda=0, pomo=0, vuelca=1, apunta=0, saca=0, ladea=0, abre=0)
ESTILOS['agustina'] = dict(base=dict(**ENSABLE, pel=V((0, 0, -.012)), pyaw=-4, ppit=0, yaw=2, hyaw=2, hpit=-2, escudo=None, garra=.28, garraD=1, manoD=V((-.37, -.09, .93)), codoD=V((-.8, .6, -.1)), lanza=V((-.34, -.52, -.42)), manoI=V((.335, .0, .90)), codoI=V((.7, .8, -.1)), asta=V((-.12, -1, .10)), dedosI=V((.10, -.06, -1)), pieI=V((.165, -.07, 0)), pieIy=16, pieD=V((-.17, .06, 0)), pieDy=-22),
    alza=dict(manoD=V((-.38, .05, 1.76)), codoD=V((-.95, .3, .1)), lanza=V((.02, .75, .62)), manoI=V((.26, -.52, 1.28)), codoI=V((.8, .4, -.5)), asta=V((-.5, -.4, .75)), dedosI=V((.1, -.9, .3))),
    golpe=dict(manoD=V((-.04, -1.04, 1.02)), codoD=V((-.6, .2, -.8)), apunta=.6, lanza=V((.34, -.88, -.30)), manoI=V((.52, .12, 1.10)), codoI=V((.4, .9, -.1)), asta=V((-.1, -.7, .5)), dedosI=V((.6, .4, -.5))),
    hunde=dict(manoD=V((.12, -.86, .84)), lanza=V((.66, -.52, -.62))), carrera=dict(lanza=V((-.22, -.80, -.38)), dedosI=None))
ESTILOS['isabel'] = dict(base=dict(pel=V((0, .02, -.015)), pyaw=-6, yaw=2, hyaw=4, hpit=-3, manoD=V((-.29, -.36, 1.13)), codoD=V((-.55, .7, -.6)), lanza=V((-.02, -.05, 1)), escudo=None, manoI=V((.30, -.07, .99)), codoI=V((.45, .9, -.1)), garra=.35, recta=0, abreD=10, abreI=4, pieI=V((.105, -.11, 0)), pieD=V((-.12, .08, 0)), pieDy=-26),
    alza=dict(pel=V((0, .06, -.02)), pyaw=-12, yaw=-8, pit=-7, hyaw=0, hpit=-8, manoD=V((-.36, -.14, 1.66)), codoD=V((-.9, .3, -.3)), lanza=V((-.08, .10, 1)), manoI=V((.17, -.36, 1.20)), codoI=V((.8, .3, -.6)), garra=.2, abreD=26, abreI=8),
    golpe=dict(pel=V((0, -.12, -.04)), pyaw=14, yaw=22, pit=2, hyaw=0, hpit=-6, manoD=V((-.24, -.95, 1.42)), codoD=V((-.8, .1, -.6)), lanza=V((0, -1, .02)), recta=1, manoI=V((.20, -.26, 1.20)), codoI=V((.8, .3, -.6)), garra=.2, abreD=34, abreI=10, pieI=V((.11, -.28, 0)), talD=12), hunde=dict(manoD=V((-.24, -.96, 1.41))))
# Druida: la hoz derecha junto a la cintura, con la boca hacia ella, y el otro brazo caído; siega de derecha a izquierda, con el brazo libre estirado hacia abajo
ESTILOS['druida'] = dict(base=dict(pel=V((0, .01, -.012)), pyaw=-5, yaw=3, hyaw=2, hpit=-3, manoD=V((-.315, -.20, 1.08)), codoD=V((-.6, .8, -.2)), lanza=V((-.10, -.12, 1)), dedosD=V((.75, -.65, 0)), escudo=None, asta=V((.12, -1, .10)), dedosI=V((.12, -.10, -1)), garra=.28, manoI=V((.31, -.03, .87)), codoI=V((.6, .85, -.1)), abreD=8, abreI=4, pieI=V((.11, -.11, 0)), pieIy=8, pieD=V((-.125, .08, 0)), pieDy=-24),
    alza=dict(pel=V((-.02, .05, -.06)), pyaw=-26, yaw=-24, pit=-2, hyaw=8, hpit=0, manoD=V((-.66, -.02, 1.40)), codoD=V((-.7, .6, -.6)), lanza=V((-.25, .30, 1)), dedosD=V((-.9, -.4, .1)), manoI=V((.36, -.29, .82)), codoI=V((.4, .9, 0)), asta=V((.10, -1, .05)), dedosI=V((.12, -.05, -1)), garra=.22, abreD=46, abreI=6, pieI=V((.13, -.26, .04)), talI=-12),
    golpe=dict(pel=V((0, -.26, -.13)), pyaw=4, ppit=5, yaw=20, pit=8, hyaw=0, hpit=-2, manoD=V((-.14, -.92, 1.20)), codoD=V((-.9, .2, .1)), lanza=V((1, -.12, -.06)), dedosD=V((.05, -1, -.05)), manoI=V((.36, -.16, .71)), codoI=V((.4, .9, 0)), asta=V((.10, -1, .05)), dedosI=V((.16, .06, -1)), garra=.15, abreD=40, abreI=8, pieI=V((.16, -.52, 0)), pieIy=6, talD=26, pieD=V((-.17, .15, 0))),
    hunde=dict(manoI=V((.37, -.13, .71)), manoD=V((.14, -.70, 1.12)), lanza=V((.90, .42, -.16)), dedosD=V((.55, -.9, -.1)), yaw=30, pyaw=8), carrera=dict(lanza=V((-.05, -.55, .84)), dedosI=None, dedosD=None))
SUELTA = lambda x, y, z, **k: dict(aseD=0, aseI=0, garra=.12, manoD=V((-x, y, z)), lanza=V((-.25, -.45, .85)), dedosD=V((-.10, -.85, -.45)), codoD=V((-.7, .5, -.6)), manoI=V((x, y, z)), asta=V((.25, -.45, .85)), dedosI=V((.10, -.85, -.45)), codoI=V((.7, .5, -.6)), **k)
# golpea el tambor que lleva en el brazo izquierdo
ESTILOS['chamana'] = dict(base=dict(manoD=V((-.26, -.42, 1.16)), codoD=V((-.9, .4, -.3)), lanza=V((.55, -.50, .66)), manoI=V((.26, -.34, 1.10)), codoI=V((.8, .5, -.5)), escudo=V((-.30, -.80, .52))),
    alza=dict(pit=-5, hpit=-6, yaw=-6, manoD=V((-.44, -.30, 1.52)), lanza=V((.10, -.30, .95)), manoI=V((.26, -.38, 1.22))), golpe=dict(pel=V((0, -.02, -.07)), pit=8, hpit=6, yaw=14, manoD=V((-.16, -.56, 1.24)), lanza=V((.80, -.05, .10)), manoI=V((.24, -.38, 1.20))), hunde=dict(manoD=V((-.20, -.58, 1.28))))
E_ = ESTILOS.get(PERSONAJE)
if E_: BASE.update(E_['base'], viento=0)
if PERSONAJE in HUMANOS and not E_:
    BASE.update(pel=V((0, .02, -.03)), pyaw=-12, yaw=6, hyaw=8, manoD=V((-.34, .17, .785)), codoD=V((-.8, .15, -.25)), lanza=V((.23, -.79, -.56)),
                manoI=V((.36, -.24, 1.17)), codoI=V((.7, .1, -.7)), asta=V((.05, .06, 1)), viento=0,
                pieI=V((.135, -.16, 0)), pieD=V((-.15, .13, 0)))
if PERSONAJE == 'cleopatra': BASE.update(carga=0, garra=.3, pyaw=-8, yaw=2, hpit=-2, manoD=V((-.30, -.05, .76)), codoD=V((-.5, .85, -.1)), lanza=V((.15, -1, .12)), manoI=V((.40, -.20, 1.11)), asta=V((.02, .02, 1)), pieI=V((.105, -.11, 0)), pieD=V((-.12, .08, 0)), pieDy=-28)  # más erguida, con los pies juntos y la derecha caída y vacía: carga saca la daga (1) o la esconde (0), y lanza es hacia dónde mira el pulgar
BAJA = pose()
# en el carro: rodillas flexionadas, inclinado hacia delante, riendas en la izquierda y espada en alto en la derecha
ALZA = dict(pel=V((0, .01, 0)), pit=-5, hpit=-12, yaw=-24, manoI=V((.20, -.50, 1.96)), codoI=V((.8, .2, -.5)), asta=V((.05, .45, .89)), garra=1)  # llama al carro con el arco en alto
MONTADO = dict(carga=1, pel=V((0, 0, -.10)), pyaw=-8, yaw=-6, pit=12, hyaw=2, hpit=-8, pieI=V((.17, -.20, 0)), pieIy=8, pieD=V((-.17, .20, 0)), pieDy=-22, manoI=V((.10, -.44, 1.08)), codoI=V((.8, .5, -.4)), asta=V((-.9, 0, .3)), manoD=V((-.40, -.24, 1.86)), codoD=V((-.9, .1, -.3)), lanza=V((.25, -.30, .92)), garra=1)
ARMA = dict(MONTADO, yaw=-26, pit=4, manoD=V((-.44, .08, 1.94)), lanza=V((-.05, .45, .88)))
TAJO = dict(MONTADO, yaw=20, pit=22, rol=-10, manoD=V((-.56, -.42, 1.10)), codoD=V((-.7, .6, .3)), lanza=V((-.35, -.90, .30)))
SAQUE = [(0, BAJA), (.22, pose(**{**SACA, 'manoD': V((-.42, -.16, 1.52)), 'codoD': V((-.9, -.1, -.3))})), (.36, pose(**SACA)), (.40, pose(**SACA, sale=0)), (.44, pose(**SACA, sale=0, coge=1)), (.62, pose(**{**SACA, 'coge': 1, 'pyaw': -32, 'yaw': -16, 'manoD': V((-.30, -.06, 1.86)), 'manoI': V((.18, -.54, 1.30))}))]  # la mano sube por fuera y saca la flecha por encima del hombro; del carcaj a la mano cambia sin verse, para que salga ya apuntando
if PERSONAJE == 'ramses':  # él la saca de la cadera
    SACA = dict(TIRA, pyaw=-24, yaw=-14, manoI=V((.26, -.48, 1.20)), codoI=V((.8, .5, -.4)), asta=V((.16, -.12, 1)), manoD=V((-.33, .15, 1.30)), codoD=V((-.6, .9, .1)), hpit=2, garra=.6)
    SAQUE = [(0, BAJA), (.32, pose(**SACA)), (.38, pose(**SACA, sale=0)), (.42, pose(**SACA, sale=0, coge=1)), (.62, pose(**{**SACA, 'coge': 1, 'pyaw': -34, 'yaw': -18, 'manoD': V((-.36, -.16, 1.42)), 'manoI': V((.16, -.56, 1.32))}))]
if PERSONAJE == 'aquiles':
    alza = pose(pel=V((0, .10, -.09)), pyaw=-30, yaw=-8, pit=-4, rol=-4, hyaw=0, hpit=4, manoD=V((-.40, .20, 1.60)), codoD=V((-.8, .5, -.2)), lanza=V((.10, -1, -.02)),
        manoI=V((.20, -.42, 1.28)), escudo=V((.25, -.95, .10)), talD=0, pieI=V((.15, -.22, .05)), talI=-14)
    golpe = pose(pel=V((0, -.40, -.21)), pyaw=8, ppit=10, yaw=22, pit=14, rol=0, hyaw=2, hpit=6, manoD=V((-.10, -1.02, 1.36)), codoD=V((-1, .2, .1)), lanza=V((.05, -1, -.13)),
        manoI=V((.46, -.42, 1.02)), codoI=V((.8, .8, .1)), escudo=V((.85, -.5, .1)), pieI=V((.13, -.68, 0)), pieIy=4, talD=34, pieD=V((-.165, .15, 0)))
    hunde = dict(golpe); hunde.update(pel=V((0, -.43, -.225)), manoD=V((-.10, -1.08, 1.33)))
    vuelve = pose(pel=V((0, -.12, -.10)), pyaw=-8, yaw=8, pit=3, manoD=V((-.44, -.36, 1.30)), lanza=V((-.05, -.62, .75)), pieI=V((.15, -.40, .05)), talI=-8, talD=12)
elif E_:
    melé = 'carrera' in E_
    alza = pose(**{**(dict(pel=V((0, .08, -.08)), pyaw=-28, yaw=-12, pit=-6, rol=-4, hyaw=2, hpit=4, pieI=V((.145, -.24, .05)), talI=-14) if melé else {}), **E_['alza']})
    golpe = pose(**{**(dict(pel=V((0, -.40, -.20)), pyaw=10, ppit=8, yaw=24, pit=16, hyaw=0, hpit=2, pieI=V((.13, -.68, 0)), pieIy=4, talD=34) if melé else {}), **E_['golpe']})
    hunde = dict(golpe); hunde.update(E_['hunde'])
    vuelve = pose(pel=V((0, -.10, -.08)), yaw=8, pit=3, pieI=V((.145, -.38, .05)), talI=-8, talD=12, **(dict(junta=1, sep=.32, resbala=.42, manoD=V((-.38, -.26, 1.14)), lanza=V((.02, -.50, .87))) if PERSONAJE == 'tercio' else {})) if melé else BAJA
else:  # tajo de arriba abajo con la espada, con el estandarte en alto
    alza = pose(pel=V((0, .08, -.07)), pyaw=-28, yaw=-12, pit=-6, rol=-4, hyaw=2, hpit=4, manoD=V((-.24, .02, 1.70)), codoD=V((-.9, .2, .1)), lanza=V((.10, .80, .60)),
                manoI=V((.40, -.20, 1.20)), asta=V((.10, -.04, 1)), pieI=V((.135, -.22, .05)), talI=-14)
    golpe = pose(pel=V((0, -.38, -.19)), pyaw=10, ppit=8, yaw=24, pit=16, hyaw=0, hpit=2, manoD=V((-.10, -1.04, .98)), codoD=V((-.9, .1, -.3)), lanza=V((-.06, -.90, .42)),
                 manoI=V((.46, -.26, 1.14)), asta=V((.12, .22, 1)), viento=10, pieI=V((.12, -.64, 0)), pieIy=4, talD=34)
    hunde = dict(golpe); hunde.update(pel=V((0, -.40, -.205)), manoD=V((-.04, -.92, .76)), lanza=V((.04, -.98, .10)))
    vuelve = pose(pel=V((0, -.12, -.09)), pyaw=-6, yaw=8, pit=3, manoD=V((-.28, -.46, 1.04)), lanza=V((.10, -.85, .40)), pieI=V((.135, -.38, .05)), talI=-8, talD=12)
hacer('reposo', 4., [(0, BAJA), (4., BAJA)], respira, True)
CICLO, APOYO, RAPIDEZ = .56, .34, 5.2  # segundos de dos zancadas, parte con el pie en el suelo y metros por segundo: el mismo VELOCIDAD de luchador.ts, para que no patine
if PERSONAJE in HUMANOS: CICLO, APOYO = 18 / 30, .22  # piernas más cortas: apoyo más breve y más vuelo entre paso y paso
if PERSONAJE == 'anubis': CICLO, APOYO, RAPIDEZ = 1.2, .28, 3.7  # marcha de zancadas largas y lentas; su velocidad es el `paso` de fichas.ts
if PERSONAJE == 'momia': CICLO, APOYO, RAPIDEZ = .9, .34, 3.  # renquea; su velocidad es el `paso` de fichas.ts
if PERSONAJE in ('tercio', 'arcabucero', 'granadero'): CICLO, APOYO, RAPIDEZ = 28 / 30, .6, 2.  # anda, que la pica pesa; su velocidad es el `paso` de fichas.ts y el de escolta.ts
def zancada(l, f, pel):
    """Pie de una carrera humana: apoya casi bajo la cadera, recoge el talón por detrás y adelanta la rodilla sin pasar de la horizontal."""
    L = RAPIDEZ * CICLO * APOYO; cy, cz = H['thigh_' + l].y + pel.y, H['thigh_' + l].z + pel.z; m, n = (H['calf_' + l] - H['thigh_' + l]).length, (H['foot_' + l] - H['calf_' + l]).length
    bola, alto = H['ball_' + l] - H['foot_' + l], V((0, 0, H['foot_' + l].z))
    tobillo = lambda y, tal: V((0, y, 0)) + alto + bola - rot('X', tal) @ bola
    def angulos(y, tal):  # cadera y rodilla con el pie en el suelo
        t = tobillo(y, tal); dy, dz = cy - t.y, cz - t.z; d = min(math.hypot(dy, dz), (m + n) * .995); r = math.acos((m * m + n * n - d * d) / (2 * m * n))
        return math.degrees(math.atan2(dy, dz) + math.acos((m * m + d * d - n * n) / (2 * m * d))), 180 - math.degrees(r)
    y0, y1, tal0, tal1 = -L * .46, L * .54, -6, 48; ca, ro = ((-16, 4, 30, 38), (46, 70, 54, 20)) if PERSONAJE == 'anubis' else ((-14, 10, 38, 38), (56, 84, 68, 34)) if TUNICA else ((-18, 14, 52, 48), (62, 104, 86, 38))  # con falda larga, la rodilla sube menos
    if f < APOYO: k = f / APOYO; return y0 + L * k, 0, tal0 * max(0, 1 - k / .25) + tal1 * max(0, (k - .45) / .55) ** 1.5
    k = (f - APOYO) / (1 - APOYO); (c1, r1), (c0, r0) = angulos(y1, tal1), angulos(y0, tal0); ks = [0, .16, .38, .62, .82, 1]
    c, r = curva(ks, [c1, *ca, c0], k), curva(ks, [r1, *ro, r0], k); e = curva([0, .3, 1], [tal1 - r1 + c1, 14, tal0 - r0 + c0], k); tal = r - c + e
    g, h = math.radians(c), math.radians(c - r); t = V((0, cy - m * math.sin(g) - n * math.sin(h), cz - m * math.cos(g) - n * math.cos(h))); q = t - tobillo(0, tal)
    return q.y, q.z, tal
def corre(p, u):
    a = 2 * math.pi * u; c, s = math.cos(a), math.sin(a); L = RAPIDEZ * CICLO * APOYO / TALLA
    for l, f0, x in (('I', 0, .075), ('D', .5, -.075)):
        f = (u + f0) % 1
        if f < APOYO: k = f / APOYO; y, z, tal = L * (k - .5) - .04, 0, 40 * max(0, k - .55) / .45
        else:  # recoge el talón, adelanta la rodilla y vuelve a pisar
            k = (f - APOYO) / (1 - APOYO); e = k * k * (3 - 2 * k); y = L * (.5 - e) - .04 - .10 * math.sin(math.pi * k); z = (.24 if TUNICA else .40) * math.sin(math.pi * k ** .8) ** 1.3; tal = 40 + 45 * math.sin(math.pi * min(1, k * 1.5)) - 55 * k
        p['pie' + l] = V((x, y, z)); p[f'pie{l}y'] = 0; p['tal' + l] = tal
    # brazos y hombros al revés que las piernas; el cuerpo sube en los dos vuelos de cada ciclo
    p.update(pel=V((.02 * s, -.02, -.075 - .045 * math.cos(2 * (a - 2 * math.pi * APOYO / 2)))), pyaw=11 * c, prol=4 * s, ppit=9, yaw=-22 * c, pit=5, hyaw=0, hpit=2)
    libre = lambda x: (4 + 38 * x, 92 + 14 * x, .20)  # el codo se cierra al ir adelante y se abre al ir atrás
    p.update(brazoD=(6 + 24 * c, 74 + 10 * c, .24), brazoI=(12 - 8 * c, 88, .22) if p['escudo'] or p.get('asta') else libre(-c)); p.update(lanza=V((-.10, -.62, .78)))
    if PERSONAJE == 'aquiles': p.update(lanza=V((.04, -1, .16 + .05 * s)), escudo=V((.45, -.88, .08)))
    if PERSONAJE in HUMANOS:  # el brazo de la espada va y viene desde el hombro, y la hoja lo sigue un instante después
        g = math.cos(a - .35); w = math.radians(58 + 7 * g); p.update(**({'asta': V((.05, .30 + .05 * s, 1)), 'brazoI': (16 - 9 * c, 100, .22)} if BASE.get('asta') else {}), brazoD=(-8 + 10 * c, 24 + 6 * g, .46, -.16), lanza=V((.16, -math.sin(w), -math.cos(w))), pel=V((.015 * s, -.02, -.055 - (.040 if PERSONAJE == 'hefesto' else .028) * math.cos(2 * (a - 2 * math.pi * APOYO / 2)))))
        for l, f0, x in (('I', 0, .06), ('D', .5, -.06)): y, z, p['tal' + l] = zancada('l' if l == 'I' else 'r', (u + f0) % 1, p['pel']); p['pie' + l] = V((x, y, z))
        if PERSONAJE == 'cleopatra': p.update(asta=V((.08, -.62 + .05 * s, .78)), brazoD=(-10 + 24 * c, 62 + 8 * g, .24, .02), lanza=V((.10, -math.cos(w := math.radians(52 + 24 * c + 8 * g)), math.sin(w))), garra=.6)  # el cetro va inclinado, con el loto por delante
    if E_: p.update(escudo=BASE['escudo'], lanza=BASE['lanza']); p.update(E_.get('carrera', {}))
    if PERSONAJE == 'lezo': f, k = 6 - 13 * c, 32 - 6 * c; w = math.radians(f + k); p.update(brazoI=(f, k, .40, .10), dedosI=V((.06, -math.sin(w), -math.cos(w))), asta=V((-.05, -math.cos(w), math.sin(w))), ladea=14 + 4 * s, pyaw=8 * c, yaw=-14 * c)
    if PERSONAJE == 'atenea': p.update(brazoD=(2 + 7 * c, 66 + 3 * c, .30))
    if PERSONAJE == 'quijote': p.update(brazoD=(-8 + 9 * c, 62 + 4 * c, .30), brazoI=(18 - 7 * c, 90, .16), pit=8, hpit=-5)  # a la carrera con la lanza ya baja
    if PERSONAJE == 'leonidas': p.update(brazoD=(-6 + 9 * c, 60 + 4 * c, .30), brazoI=(24 - 6 * c, 92, .10), pit=9, hpit=-4)  # carga de hoplita: escudo por delante y lanza baja
    if PERSONAJE in ('tercio', 'arcabucero', 'granadero'):  # al paso, siempre con un pie en el suelo: cae de talón, rueda y despega de punta; la pica ya va calada
        for l, f0, x in (('I', 0, .10), ('D', .5, -.10)):
            f = (u + f0) % 1; k = f / APOYO if f < APOYO else (f - APOYO) / (1 - APOYO); e = k * k * (3 - 2 * k)
            p['pie' + l], p['tal' + l] = (V((x, L * (k - .5), 0)), -10 * max(0, 1 - k / .2) + 34 * max(0, (k - .6) / .4) ** 1.5) if f < APOYO else (V((x, L * (.5 - e), .09 * math.sin(math.pi * k))), 34 + 14 * math.sin(math.pi * min(1, k * 1.6)) - 44 * e)
        b = math.cos(2 * (a - math.pi * APOYO))
        if PERSONAJE == 'arcabucero': p.update(brazoD=None, brazoI=None, pel=V((.018 * s, -.02, -.05 + .014 * b)), pyaw=6 * c, prol=2 * s, ppit=3, yaw=-8 * c, pit=3, hyaw=0, hpit=2, manoD=V((-.13, -.36, 1.02 + .010 * b)), lanza=V((.72, -.10, .68)), pieDy=-6, pieIy=6)
        elif PERSONAJE == 'granadero': g = 24 * c; p.update(brazoD=None, brazoI=(-2 + g, 14 + .35 * g, .16), asta=V((.05, -1, .1)), dedosI=V((.05, -math.sin(w := math.radians(12 + 1.35 * g)), -math.cos(w))), pel=V((.012 * s, -.01, -.035 + .012 * b)), pyaw=5 * c, prol=1.5 * s, ppit=1, yaw=-6 * c, pit=0, hyaw=0, hpit=0, pieDy=-6, pieIy=6)  # al paso de parada: tieso, el mosquete al hombro y el brazo libre al compás
        else: p.update(CALADA, sep=.78, pel=V((.018 * s, -.02, -.075 + .014 * b)), pyaw=-14 + 5 * c, prol=2 * s, ppit=3, yaw=-22 - 3 * c, pit=5, hyaw=6, hpit=2, brazoD=None, brazoI=None,
            manoD=V((-.29, .16 + .015 * s, 1.05 + .012 * b)), codoD=V((-.3, 1, -.1)), lanza=V((.06, -1, .07 - .008 * b)), pieDy=-14, pieIy=0)
    if PERSONAJE == 'capitan':  # la espada por delante y el brazo libre al compás
        f, k = -4 - 38 * -c, 88 + 14 * -c; w = math.radians(f + k); p.update(brazoI=(f, k, .24), asta=V((.05, -math.cos(w), math.sin(w))), brazoD=(-6 + 14 * c, 58 + 8 * c, .34), pit=8, hpit=-3)
    if PERSONAJE == 'guillermo': p.update(brazoD=(-6 + 16 * c, 50 + 10 * c, .36), lanza=V((.10, -.80, .40)), pit=8, hpit=-3)
    if PERSONAJE in ('federico', 'balduino'): f, k = -4 - 30 * -c, 74 + 12 * -c; w = math.radians(f + k); p.update(brazoI=(f, k, .26), asta=V((.05, -math.cos(w), math.sin(w))), dedosI=None, brazoD=(-8 + 16 * c, 52 + 8 * c, .34, .05), pit=6, hpit=-2)
    if PERSONAJE == 'bismarck': f, k = -4 - 30 * -c, 74 + 12 * -c; w = math.radians(f + k); p.update(brazoI=(f, k, .28), asta=V((.05, -math.cos(w), math.sin(w))), dedosI=None, brazoD=(-8 + 14 * c, 50 + 8 * c, .38, .05), lanza=V((-.02, -.90, .28)), pit=7, hpit=-2)
    if PERSONAJE == 'agustina': f, k = -4 - 30 * -c, 76 + 12 * -c; w = math.radians(f + k); p.update(brazoI=(f, k, .26), asta=V((.05, -math.cos(w), math.sin(w))), brazoD=(-8 + 14 * c, 34 + 8 * c, .42, .05), pit=8, hpit=-3)
    if PERSONAJE == 'druida': f, k = -4 - 28 * -c, 70 + 12 * -c; w = math.radians(f + k); p.update(brazoI=(f, k, .26), asta=V((.05, -math.cos(w), math.sin(w))), brazoD=(-6 + 14 * c, 52 + 8 * c, .34, .05), pit=7, hpit=-3, abreD=22, abreI=16)
    if PERSONAJE == 'hefesto':  # echado hacia delante y con peso; los brazos van y vienen desde el hombro y las herramientas siguen al antebrazo
        p.update(pit=13, hpit=-9, prol=5 * s)
        for b, h, d in (('brazoD', 'lanza', 1), ('brazoI', 'asta', -1)): x = d * math.cos(a - .2); f, k = -4 + 30 * x, 66 + 16 * x; w = math.radians(f + k + 62); p.update({b: (f, k, .26), h: V((.06 * d, -math.sin(w), -math.cos(w)))})
    if PERSONAJE == 'zeus': p.update(asta=None, brazoD=(4 + 18 * c, 72 + 8 * c, .30), brazoI=libre(-c))
    if E_ and not p['lanza']: p['brazoD'] = libre(c)
    if PERSONAJE == 'hercules':  # la clava sigue al hombro, sujeta, y el otro brazo marca el compás
        f, k, x = libre(-c); w = math.radians(f + k); p.update(brazoD=None, lanza=BASE['lanza'], manoD=BASE['manoD'] + V((0, -.03 + .02 * c, -.03)), codoD=BASE['codoD'], brazoI=(f, k, x), asta=V((.05, -math.cos(w), math.sin(w))), garraI=.7, pit=7, hpit=-3)
    if PERSONAJE == 'anubis':  # marcha implacable: el tronco erguido y la mirada fija no se inmutan, el cetro va en alto y solo trabajan las piernas
        p.update(pel=V((.012 * s, -.02, -.085 - .016 * math.cos(2 * (a - 2 * math.pi * APOYO / 2)))), pyaw=9 * c, prol=1.5 * s, ppit=3, yaw=-11 * c, pit=2, hyaw=0, hpit=4, brazoD=None, manoD=V((-.44, -.36 + .035 * c, 1.32)), codoD=BASE['codoD'], lanza=V((.02, -.10 + .03 * s, 1)), brazoI=(-2 - 15 * c, 34 - 6 * c, .22))
        for l, f0, x in (('I', 0, .06), ('D', .5, -.06)): y, z, p['tal' + l] = zancada('l' if l == 'I' else 'r', (u + f0) % 1, p['pel']); p['pie' + l] = V((x, y, z))
    if PERSONAJE == 'momia':  # muerta que corre: se vuelca sobre la pierna sana y arrastra la otra, rígida y con el empeine por el suelo; el tronco va a bandazos, la cabeza cuelga y los brazos buscan la presa
        sana = math.cos(a - math.pi * APOYO); tarde = math.cos(a - math.pi * APOYO - .8)  # 1 con todo el peso en la sana y -1 en la mala; cabeza y brazos van con retraso
        p.update(pel=V((.05 * sana, -.02, -.12 + .035 * sana)), pyaw=10 * c, ppit=12, prol=-5 * sana, yaw=-6 * c, pit=20 + 4 * s, rol=12 * sana, hyaw=9 * tarde, hpit=6 - 5 * tarde, hrol=-16 + 9 * tarde, boca=1.05 + .2 * tarde, garra=.3,
                 brazoD=None, manoD=V((-.36 + .05 * tarde, -.50 - .07 * s, 1.06 + .06 * tarde)), codoD=V((-.9, .5, -.2)), brazoI=None, manoI=V((.20 + .06 * tarde, -.80 - .05 * s, 1.36 + .07 * tarde)), codoI=V((.9, .2, -.5)))
        y, z, p['talI'] = zancada('l', u, p['pel']); p['pieI'] = V((.08, y, z))
        f = (u + .5) % 1; L = RAPIDEZ * CICLO * APOYO; k = max(0, (f - APOYO) / (1 - APOYO)); e = k * k * (3 - 2 * k); g = f / APOYO
        p.update(pieD=V((-.09 - .13 * math.sin(math.pi * k), -L * .46 + L * (g if g < 1 else 1 - e), .03 * math.sin(math.pi * k))), pieDy=-24, talD=50 * max(0, g - .3) / .7 if g < 1 else 50 + 12 * math.sin(math.pi * k) - 50 * k ** 3)
    if PERSONAJE == 'isabel': p.update(brazoD=(4 + 14 * c, 78 + 6 * c, .30), brazoI=(2 - 22 * c, 58 - 10 * c, .24), lanza=V((-.06, -.34 - .06 * c, .94)), pit=7, hpit=-3, abreD=18, abreI=14)  # el cetro va derecho, sin barrer el aire
    if PERSONAJE in AMBAS or PERSONAJE == 'dama': p.update(brazoD=None, brazoI=None)
    if 'ala' in p: p.update(ala=-8 + 7 * math.cos(2 * a), pliega=50)
    if PERSONAJE == 'ishtar': p.update(ala=6 * math.cos(2 * a - .6), abre=.20, brazoD=(2 + 26 * c, 66 + 14 * c, .20), brazoI=(4 - 14 * c, 62 - 6 * c, .30), asta=V((.10, -.86, .50 - .06 * c)), pyaw=9 * c, yaw=-16 * c)
ARRANCA = .5 if PERSONAJE == 'tercio' else 0  # parte del ciclo en la que empieza: el derecho acaba de pisar, tras el primer paso de «cala»
hacer('carrera', CICLO, [(0, BAJA), (CICLO, BAJA)], lambda p, u: corre(p, u + ARRANCA), True)
if PERSONAJE == 'tercio':
    corre(p0 := pose(), 0); corre(p1 := pose(), ARRANCA); calada, paso = ({k: p[k] for k in BASE} for p in (p0, p1))
    QUIETO = .45; PRIMERO = 2 * (paso['pieI'].y - BASE['pieI'].y) * TALLA / RAPIDEZ; print('primer paso', PRIMERO)  # segundos: los mismos de luchador.ts
    def cala(p, u):  # baja la pica con los pies quietos y da el primer paso mientras el juego lo lleva de 0 a RAPIDEZ: el izquierdo no se mueve del suelo y el derecho pasa por el aire
        t = u * 1.2 - QUIETO
        if t >= PRIMERO: return corre(p, ARRANCA + (t - PRIMERO) / CICLO)
        k = max(0, t / PRIMERO); e = k * k * (3 - 2 * k); I, D = BASE['pieI'], BASE['pieD']
        p.update(pieI=I.lerp(paso['pieI'], k * k), pieIy=BASE['pieIy'] * (1 - k), talI=paso['talI'] * k ** 3, pieD=D.lerp(paso['pieD'], e) + V((0, 0, .09 * math.sin(math.pi * k))), pieDy=BASE['pieDy'] + (paso['pieDy'] - BASE['pieDy']) * e, talD=paso['talD'] * k ** 3 + 34 * math.sin(math.pi * min(1, k * 1.3)))
    hacer('cala', 1.2, [(0, BAJA), (.28, pose(junta=1, sep=.42, resbala=.5, pel=V((0, 0, -.04)), pyaw=-14, yaw=-14, manoD=V((-.34, -.02, 1.16)), codoD=V((-.2, 1, -.4)), codoI=V((.8, .3, -.6)), lanza=V((.03, -.66, .75)))), (.64, paso), (1.2, paso)], cala)
    def marcha(p, u):  # la pica al hombro derecho, sujeta por abajo, y el otro brazo suelto al compás
        a = 2 * math.pi * u; c, s = math.cos(a), math.sin(a); corre(p, u); g = math.radians(12 + 22 * c)
        p.update(junta=0, resbala=.55, pyaw=5 * c, yaw=-7 * c, pit=2, ppit=2, hyaw=0, hpit=2, manoD=V((-.24, -.32, 1.10 + .008 * s)), codoD=V((-.6, .5, -.8)), lanza=V((.03, .32 + .01 * s, .50)), pieDy=-6, pieIy=6, brazoI=(-4 + 20 * c, 26 + 6 * c, .20), asta=V((.05, -math.cos(g), math.sin(g))))
    hacer('marcha', CICLO, [(0, BAJA), (CICLO, BAJA)], marcha, True)
if PERSONAJE in ('arcabucero', 'granadero'): hacer('marcha', CICLO, [(0, BAJA), (CICLO, BAJA)], corre, True)
# salto hacia atrás para volver al sitio: se agacha, empuja, recoge las piernas y cae flexionando. Los pies están en el aire entre IMPULSO y CAIDA de luchador.ts
mueve = lambda k, dy, dz: BASE[k] + (V((0, dy * .4, dz * (.4 if dz > 0 else 1.5))) if PERSONAJE == 'cleopatra' else V((0, dy, dz))); pI, pD = BASE['pieI'], BASE['pieD']
apoya = dict(manoI=V((.42, -.52, .95)), codoI=V((.9, .3, -.2)), asta=V((.05, -.45, .89))) if PERSONAJE == 'cleopatra' else {}  # agachada, el cetro se inclina hacia delante para que la muñeca no se doble
if PERSONAJE == 'capitan':  # mete la bengala en el cinto, coge la empuñadura mientras la izquierda ladea la vaina, y tira; al volver, al revés
    guardia = pose(**{**ACERO, 'pel': V((0, -.02, -.06)), 'pyaw': -16, 'yaw': -4, 'manoD': V((-.38, -.30, 1.10)), 'codoD': V((-.8, .6, -.2)), 'lanza': V((.12, -.80, .50)), 'manoI': V((.40, -.20, 1.04)), 'codoI': V((.6, .8, -.1)), 'asta': V((.2, -.6, .7)), 'garra': .4}); tira = dict(lleva=0, pomo=1, posa=1, garra=1, ladea=26, abre=8)
    guarda = lambda k: pose(mete=1, lleva=k, hpit=6, pyaw=-10, yaw=8, posa=.5, codoD=V((-1, .3, -.1)))
    saca = [(.22, guarda(1)), (.28, guarda(0)), (.46, pose(**tira, pyaw=-10, yaw=12, hpit=5, codoD=V((-1, .1, .1)))), (.68, pose(**tira, saca=.6, pyaw=-20, yaw=-4, pit=-3, pel=V((0, .05, -.06)), codoD=V((-1, .2, .3))))]
    barre = {**guardia, 'manoD': V((-.30, -.42, 1.24)), 'lanza': V((.9, -.45, -.10))}  # la hoja pasa por delante: de la vaina a la guardia va casi a la dirección contraria
    mete = lambda t, **k: [(t - .09, {**barre, **k}), (t, pose(**{**tira, 'saca': .6, 'codoD': V((-1, .2, .3)), **k})), (t + .24, pose(**{**tira, 'hpit': 8, 'yaw': 12, 'codoD': V((-1, .1, .1)), **k})), (t + .42, guarda(0)), (t + .48, guarda(1)), (t + .74, BAJA)]
    hacer('desenvaina', .95, [(0, BAJA), *saca, (.79, barre), (.90, guardia), (.95, guardia)])
if PERSONAJE == 'artemisia':  # suelta el pomo, le da la vuelta a la mano y tira hacia arriba; al volver, envaina según cae del salto
    guardia = pose(**{**FUERA, 'pel': V((0, -.02, -.05)), 'manoD': V((-.37, -.32, 1.06)), 'codoD': V((-.8, .6, -.2)), 'lanza': V((.12, -.74, .62)), 'manoI': V((.40, -.14, .98)), 'codoI': V((.6, .8, -.1))}); tira = dict(vuelca=1, ladea=4, abre=4, garraD=1)
    saca = [(.07, pose(garraD=.2, vuelca=.5, ladea=2, pyaw=-12, hpit=3)), (.16, pose(**tira, pyaw=-15, yaw=0, pel=V((0, .02, -.05)), hpit=2)), (.31, pose(**tira, saca=.5, pyaw=-22, yaw=-8, pit=-3, pel=V((0, .05, -.06)), codoD=V((-1, .2, .3)), manoI=V((.34, -.30, 1.10)), codoI=V((.7, .7, -.3))))]
    mete = lambda t, **k: [(t, pose(**{**tira, 'saca': .5, 'codoD': V((-1, .2, .3)), **k})), (t + .22, pose(**tira, hpit=8, **k)), (t + .32, pose(garraD=.2, vuelca=.5, ladea=2, hpit=4, **k)), (t + .42, BAJA)]
if PERSONAJE == 'guillermo':  # levanta el sable del suelo, la izquierda le sale al encuentro, se lleva la vaina a la cadera mientras el puño gira a la empuñadura, y tira; al volver, al revés y lo planta
    guardia = pose(**BLANDE, pel=V((0, -.02, -.06)), pyaw=-16, yaw=-4, hpit=0, manoD=V((-.38, -.30, 1.10)), codoD=V((-.8, .6, -.2)), lanza=V((.12, -.80, .50)))
    alzado = lambda **k: pose(**{**dict(coge=1, vuelca=.45, garraI=.9, garraD=.8, vpos=V((-.07, -.40, 1.22)), veje=V((.42, .10, -.90)), vfilo=V((-.45, -.90, -.1)), pyaw=-8, yaw=4, pit=0, hpit=9, hyaw=2, codoI=V((1, .3, 0)), codoD=V((-1, .2, -.1))), **k})
    tira = lambda x, **k: pose(**{**CADERA, **dict(saca=x, pyaw=-10, yaw=12, pit=1, hpit=8, codoD=V((-1, .1, .1))), **k}); fuera = dict(pyaw=-16, yaw=2, pit=-3, hpit=1, codoD=V((-1, .2, .3)))
    saca = [(.14, pose(vpos=V((-.18, -.34, 1.06)), veje=V((.12, -.06, -1)), vfilo=V((-.85, -.6, 0)), vuelca=.1, hpit=5, manoI=V((.26, -.26, 1.0)), codoI=V((.9, .5, -.1)), dedosI=V((-.4, -.8, -.4)), asta=V((-.3, -.3, .8)), garraI=.3)), (.30, alzado()), (.50, tira(0)), (.70, tira(.42, **fuera))]
    barre = {**guardia, 'manoD': V((-.30, -.50, 1.30)), 'lanza': V((.75, -.40, .30))}
    mete = lambda t, **k: [(t - .10, {**barre, **k}), (t, tira(.42, **{**fuera, **k})), (t + .24, tira(0, **k)), (t + .46, alzado(**k)), (t + .66, pose(vpos=V((-.20, -.32, 1.03)), veje=V((.05, -.08, -1)), vuelca=.05, hpit=3, garraI=.4, manoI=V((.30, -.22, .98)), codoI=V((.8, .7, -.1)), dedosI=V((-.2, -.8, -.6)), asta=V((-.2, -.6, .6)))), (t + .84, pose(pel=V((0, .012, -.016)), pit=-2)), (t + 1.05, BAJA)]
    hacer('desenvaina', 1.0, [(0, BAJA), *saca, (.83, barre), (.95, guardia), (1.0, guardia)])
if PERSONAJE in ('artemisia', 'capitan', 'guillermo'):
    g = lambda **k: {**guardia, **k}
    hacer('salto', {'capitan': 1.8, 'guillermo': 2.1}.get(PERSONAJE, 1.4), [(0, guardia), (.14, g(pel=V((0, -.04, -.27)), pit=24, hpit=-8, manoD=V((-.40, -.18, .94)), manoI=V((.44, .02, .84)))), (.21, g(pel=V((0, .13, .02)), pit=-12, hpit=6, talI=50, talD=36, manoD=V((-.42, -.36, 1.18)), manoI=V((.46, -.24, 1.14)))),
        (.44, g(pel=V((0, .06, .03)), pit=18, hpit=-6, pieI=pI + V((0, -.12, .38)), talI=26, pieD=pD + V((0, -.10, .30)), talD=48, manoD=V((-.44, -.36, 1.22)), manoI=V((.50, -.20, 1.20)))), (.64, g(pel=V((0, -.05, .01)), pit=8, hpit=2, pieI=pI + V((0, .04, .10)), talI=24, pieD=pD + V((0, .10, .03)), talD=30, manoD=V((-.43, -.34, 1.18)), manoI=V((.52, -.14, 1.12)))),
        (.72, g(pel=V((0, .02, -.14)), pit=16, talI=8, talD=10, manoI=V((.48, -.16, .98)))), (.82, g(pel=V((0, .06, -.28)), pit=24, hpit=-12, manoI=V((.46, -.18, .86)))), *mete(.98)])
elif PERSONAJE == 'marine':  # solo salta al volver de Iwo Jima: con el fusil a la espalda, y se lo descuelga ya en su sitio
    g = lambda **k: pose(**{**dict(colgado=1, suelta=1, manoD=V((-.37, -.05, 1.06)), codoD=V((-.7, .7, -.1)), lanza=V((-.1, -.5, 1)), manoI=V((.36, -.10, 1.06)), codoI=V((.8, .6, -.1))), **k})
    hacer('salto', 2.2, [(0, g()), (.14, g(pel=V((0, -.04, -.27)), pit=24, hpit=-8, manoD=V((-.38, .08, .94)), manoI=V((.38, .06, .94)))), (.21, g(pel=V((0, .13, .02)), pit=-12, hpit=6, talI=50, talD=36, manoD=V((-.42, -.28, 1.16)), manoI=V((.42, -.28, 1.18)))),
        (.44, g(pel=V((0, .06, .03)), pit=18, hpit=-6, pieI=pI + V((0, -.12, .38)), talI=26, pieD=pD + V((0, -.10, .30)), talD=48, manoD=V((-.46, -.24, 1.20)), manoI=V((.46, -.24, 1.22)))), (.64, g(pel=V((0, -.05, .01)), pit=8, hpit=2, pieI=pI + V((0, .04, .10)), talI=24, pieD=pD + V((0, .10, .03)), talD=30, manoD=V((-.46, -.18, 1.16)), manoI=V((.46, -.18, 1.16)))),
        (.72, g(pel=V((0, .02, -.14)), pit=16, talI=8, talD=10)), (.83, g(pel=V((0, .06, -.32)), pit=28, hpit=-14, manoD=V((-.40, -.16, .90)), manoI=V((.40, -.18, .90)))), (1.14, g(pel=V((0, .01, -.03)))), (1.36, g(suelta=.9, hyaw=-8, hpit=4, manoD=V((-.38, .02, 1.14)), codoD=V((-.7, .8, 0)), manoI=V((.26, -.18, 1.16)))),
        (1.62, pose(colgado=.72, suelta=.4, hyaw=-6, hpit=4, manoD=V((-.40, .04, 1.18)), codoD=V((-.7, .8, 0)), canon=V((-.05, .25, 1)), lomo=V((-.2, 1, 0)))), (1.88, pose(colgado=.1, manoD=V((-.32, -.12, 1.34)), codoD=V((-.9, .4, -.3)), canon=V((-.12, .40, .9)), lomo=V((-.15, -.2, .4)))), (2.2, BAJA)])
else: hacer('salto', 1.1, (lambda ps: [(t, {**p, **AGARRA, 'vara': V((0, -.70, .70)), 'lanza': V((0, -.70, .70)), 'manoD': p['manoD'] + V((-.04, .08, .10))} if 0 < i < len(ps) - 1 else p) for i, (t, p) in enumerate(ps)] if PERSONAJE == 'federico' else [(t, {**p, **SABLE_B} if 0 < i < len(ps) - 1 else p) for i, (t, p) in enumerate(ps)] if PERSONAJE == 'bismarck' else ps)([(0, BAJA), (.14, pose(pel=V((0, -.04, -.27)), pit=24, hpit=-8, manoD=mueve('manoD', .14, -.12), **(apoya or dict(manoI=mueve('manoI', .02, -.16))))),
    (.21, pose(pel=V((0, .13, .02)), pit=-12, hpit=6, talI=50, talD=36, manoD=mueve('manoD', -.10, .14), **(apoya or dict(manoI=mueve('manoI', -.04, .14))))),
    (.44, pose(pel=V((0, .06, .03)), pit=18, hpit=-6, pieI=pI + V((0, -.12, .38)), talI=26, pieD=pD + V((0, -.10, .30)), talD=48, manoD=mueve('manoD', -.16, .20), **(apoya or dict(manoI=mueve('manoI', -.06, .16))))),
    (.64, pose(pel=V((0, -.05, .01)), pit=8, hpit=2, pieI=pI + V((0, .04, .10)), talI=24, pieD=pD + V((0, .10, .03)), talD=30, manoD=mueve('manoD', -.08, .16), **(apoya or dict(manoI=mueve('manoI', -.02, .12))))),
    (.72, pose(pel=V((0, .02, -.14)), pit=16, talI=8, talD=10, manoD=mueve('manoD', 0, 0), **(apoya or dict(manoI=mueve('manoI', 0, -.04))))),
    (.83, pose(pel=V((0, .06, -.32)), pit=28, hpit=-14, manoD=mueve('manoD', .08, -.16), **(apoya or dict(manoI=mueve('manoI', .02, -.20))))), (1.1, BAJA)]))
sube = [(.20, pose(pel=V((0, .05, -.05)), pyaw=-20, manoD=V((-.36, -.34, 1.14)), codoD=V((-.8, .4, -.4)), lanza=V((.05, -.80, .60))))] if PERSONAJE in HUMANOS and not E_ else []  # la espada sale de abajo: sube por delante para que la muñeca no dé la vuelta de golpe
if PERSONAJE == 'balduino': sube = [(.24, pose(**EMPUNA(-.10, -1, .05, panza=V((-1, 0, 0))), pel=V((0, .02, -.04)), manoD=V((-.26, -.42, 1.20)), codoD=V((-.9, .5, -.2)), dedosD=V((.4, -1, -.1)), manoI=V((.24, -.40, 1.12)), dedosI=V((-.1, -1, 0)), garraI=.3, abreD=16, abreI=10))]
corta = [(.62, pose(pel=V((0, -.18, -.13)), pyaw=-8, ppit=4, yaw=8, pit=6, hyaw=0, hpit=2, manoD=V((-.20, -.84, 1.50)), codoD=V((-.9, .1, -.3)), lanza=V((.06, -.25, 1)), manoI=V((.43, -.12, 1.16)), asta=V((.10, .02, 1)), pieI=V((.133, -.50, .03)), talD=18))] if PERSONAJE in HUMANOS and not E_ else []
if PERSONAJE == 'cleopatra':  # puñalada recta: saca la daga de la espalda, bajo la capa, la clava con todo el cuerpo y la vuelve a esconder. El cetro sigue plantado a su lado
    sube = corta = []; clava = dict(pyaw=6, ppit=6, yaw=22, pit=8, hyaw=0, hpit=2, codoD=V((-.25, .2, -1)), lanza=V((.02, -1, .45)), pieI=V((.12, -.52, 0)), talD=30)
    espalda = dict(manoD=V((-.17, .21, .93)), codoD=V((-.75, .6, -.1)), lanza=V((1, .10, -.25)))  # la hoja cruza los riñones: el puño la tapa al aparecer
    busca = pose(pel=V((0, .04, -.05)), pyaw=-16, yaw=-8, pit=3, **espalda)
    saca = pose(pel=V((0, .06, -.07)), pyaw=-22, yaw=-13, pit=2, manoD=V((-.42, .14, .97)), codoD=V((-.4, 1, .1)), lanza=V((.45, -.65, -.45)))
    alza = pose(pel=V((0, .07, -.08)), pyaw=-26, yaw=-16, pit=2, hyaw=2, hpit=2, manoD=V((-.36, .02, 1.04)), codoD=V((-.25, 1, .1)), lanza=V((.10, -1, .25)), pieI=V((.12, -.20, .04)), talI=-10)
    golpe = pose(pel=V((0, -.30, -.15)), manoD=V((-.12, -.98, 1.05)), **clava); hunde = pose(pel=V((0, -.33, -.16)), manoD=V((-.11, -1.04, 1.07)), **clava)
    vuelve = pose(pel=V((0, -.14, -.09)), pyaw=-10, yaw=0, pit=4, manoD=V((-.40, -.20, 1.00)), lanza=V((.10, -.95, .22)), pieI=V((.115, -.36, .04)), talI=-8, talD=12)
    guarda = pose(pel=V((0, -.02, -.06)), pyaw=-14, yaw=-6, pit=3, pieI=V((.11, -.20, 0)), **espalda)
    for p_ in (busca, saca, alza, golpe, hunde, vuelve, guarda): p_.update(apoya, garra=1, carga=1, manoI=V((.42, p_['pel'].y - .32, .95)))
if PERSONAJE == 'anubis': corta = [(.61, pose(pel=V((0, -.12, -.09)), pyaw=-10, ppit=3, yaw=2, pit=4, hyaw=0, hpit=2, manoD=V((-.30, -.50, 1.62)), codoD=V((-.9, .3, -.4)), lanza=V((.02, -.06, 1)), manoI=V((.42, -.28, 1.12)), codoI=V((.8, .6, -.4)), pieI=V((.133, -.46, .03)), talD=16))]  # la luna pasa por encima antes de caer
if PERSONAJE in ('arquero', 'ramses'):  # suelta en el `impacto` de fichas.ts
    hacer('ataque', 2.2, [*SAQUE, (.82, pose(**MONTA)), (1.08, pose(**TENSA)), (1.20, pose(**TENSA)), (1.27, golpe), (1.50, golpe), (2., pose(sale=0)), (2.2, BAJA)])
elif PERSONAJE == 'ishtar':  # alza el arco, la flecha de luz le nace entre los dedos, tensa hasta la mejilla y suelta en el `impacto` de fichas.ts
    MIRA = dict(TIRA, garraI=1, hpit=-3, hyaw=2)
    nace = pose(**{**MIRA, 'pyaw': -40, 'yaw': -16, 'garraD': .55, 'abre': .10, 'manoI': V((.20, -.58, 1.30)), 'codoI': V((.8, .5, -.4)), 'asta': V((.16, -.12, 1)), 'manoD': V((-.15, -.30, 1.28)), 'codoD': V((-.8, .5, -.2))})
    monta = pose(**{**MONTA, **MIRA, 'garraD': .8, 'sale': 1, 'abre': .16}); tensa = pose(**{**TENSA, **MIRA, 'garraD': .85, 'sale': 1, 'abre': .30}); aguanta = {**tensa, 'pit': -4, 'abre': .34, 'manoD': tensa['manoD'] + V((-.01, .025, 0))}
    suelta = pose(**{**E_['golpe'], **MIRA, 'garraD': .10, 'abre': .20}); sigue = {**suelta, 'manoD': suelta['manoD'] + V((-.08, .05, -.03)), 'abre': .24}
    hacer('ataque', 2.3, [(0, BAJA), (.36, nace), (.44, {**nace, 'sale': .05}), (.66, monta), (1.02, tensa), (1.21, aguanta), (1.26, suelta), (1.48, sigue), (1.88, pose(**{**MIRA, 'pyaw': -36, 'yaw': 4, 'manoI': V((.30, -.44, 1.16)), 'codoI': V((.7, .7, -.3)), 'asta': V((.12, -.28, 1)), 'manoD': V((-.34, .02, 1.02)), 'codoD': V((-.6, .8, -.2)), 'garraD': .22})), (2.3, BAJA)])
elif PERSONAJE == 'momia':  # Mordisco: echa atrás la cabeza, se lanza al cuello, aguanta, arranca de un tirón y vuelve a morder. Muerde en IMPACTO y en OTRO_BOCADO de poderes.ts
    agarra = dict(manoD=V((-.27, -.90, 1.17)), codoD=V((-1, .2, -.35)), manoI=V((.27, -.90, 1.17)), codoI=V((1, .2, -.35)), garra=.7, pieI=V((.14, -.52, 0)), pieIy=4, talD=26, pyaw=0, hyaw=0)
    coge = pose(**{**agarra, 'pel': V((0, -.06, -.12)), 'pit': -18, 'hpit': -42, 'boca': 1.35, 'garra': .2, 'manoD': V((-.40, -.50, 1.50)), 'manoI': V((.40, -.50, 1.50)), 'talD': 8})
    muerde = lambda **k: pose(**{**agarra, 'pel': V((0, -.40, -.16)), 'ppit': 10, 'yaw': 0, 'pit': 34, 'rol': 0, 'hpit': 32, 'boca': .1, **k})
    sigue = dict(pel=V((0, -.54, -.19)), manoD=V((-.27, -1.04, 1.17)), manoI=V((.27, -1.04, 1.17)))  # el mordido se echa atrás y ella no lo suelta
    tira = pose(**{**agarra, 'pel': V((0, -.14, -.10)), 'yaw': -16, 'pit': -14, 'rol': -8, 'hyaw': -26, 'hpit': -26, 'boca': .25, 'talD': 12})
    hacer('ataque', 2.3, [(0, BAJA), (.16, pose(pel=V((0, -.08, -.15)), pit=26, hpit=10, boca=.8)), (.42, coge), (.50, coge), (.64, muerde(boca=1.35)), (.70, muerde()), (.82, muerde(hyaw=12, rol=5, **sigue)), (.92, muerde(hyaw=-12, rol=-5, **sigue)), (1.02, muerde(hyaw=8, rol=3, **sigue)),
        (1.18, tira), (1.28, tira), (1.44, muerde(boca=1.35, yaw=8)), (1.50, muerde(yaw=8, pel=V((0, -.40, -.22)))), (1.62, muerde(yaw=8, boca=.5, hyaw=10, pel=V((0, -.40, -.24)))), (1.72, muerde(yaw=8, hyaw=-8, pel=V((0, -.40, -.24)))), (1.84, muerde(yaw=8, boca=.4, pel=V((0, -.38, -.22)))), (2.3, BAJA)])
elif PERSONAJE == 'cleopatra':  # la esconde antes de que basico() la mande de vuelta, a los 1,31 s
    hacer('ataque', 1.6, [(0, BAJA), (.24, {**busca, 'carga': 0}), (.28, busca), (.40, saca), (.48, alza), (.54, alza), (.70, golpe), (.90, hunde), (1.06, vuelve), (1.20, guarda), (1.26, {**guarda, 'carga': 0}), (1.6, BAJA)])
elif PERSONAJE == 'patton':  # Cruza la fusta, la izquierda la agarra por la vara y se la lleva al costado; él saca el revólver cruzando la mano, dispara y lo deja todo como estaba. El disparo, en el segundo que dice «impacto» en fichas.ts
    izq = dict(manoI=V((.44, -.11, 1.01)), codoI=V((.8, .8, -.1)), asta=V((-.15, -1, .22)), dedosI=V((.05, -.1, -1)), pasa=1)
    TIENDE = dict(pit=4, hpit=9, hyaw=8, yaw=8, manoD=V((-.10, -.36, 1.16)), codoD=V((-.9, .1, -.5)), lanza=V((-.1, -.1, 1)), dedosD=V((.95, .20, -.10)))
    cruza = pose(**TIENDE, manoI=V((.28, -.30, 1.19)), codoI=V((1, .3, -.1)), asta=V((-1, -.1, 0)), dedosI=V((-.1, -.9, .1)), garraI=.25)
    agarra = lambda k, g=1: pose(**TIENDE, manoI=V((.205, -.327, 1.115)), codoI=V((1, .3, -.2)), asta=V((-1, -.1, 0)), dedosI=V((-.1, -.7, -.6)), garraI=g, pasa=k)
    coge = lambda k: pose(**izq, pit=5, hpit=7, hyaw=8, yaw=10, manoD=V((.235, -.27, 1.04)), codoD=V((-.6, -.6, -.5)), lanza=V((-.5, -.8, .2)), dedosD=V((.35, -.1, -.9)), empuña=k)
    saca = pose(**izq, manoD=V((-.10, -.44, 1.20)), codoD=V((-.8, .2, -.6)), lanza=V((-.1, -.3, 1)), dedosD=V((.3, -1, -.2)), empuña=1)
    apunta = dict(izq, pel=V((0, -.02, -.03)), pyaw=16, yaw=16, pit=-2, hyaw=0, hpit=2, empuña=1, manoD=V((-.13, -.80, 1.43)), codoD=V((-.8, .1, -.7)), lanza=V((.04, .02, 1)), dedosD=V((.06, -1, .01))); tiro = {**apunta, 'pit': -7, 'yaw': 13, 'manoD': V((-.14, -.70, 1.52)), 'dedosD': V((.06, -1, .42)), 'lanza': V((.04, .42, 1))}
    hacer('ataque', 3.2, [(0, BAJA), (.26, cruza), (.36, agarra(0)), (.44, agarra(1)), (.68, coge(0)), (.75, coge(1)), (.90, saca), (1.10, pose(**apunta)), (1.28, pose(**apunta)), (1.34, pose(**tiro)), (1.52, pose(**apunta)), (1.74, pose(**apunta)), (1.96, saca), (2.14, coge(1)), (2.22, coge(0)), (2.46, agarra(1)), (2.54, agarra(0)), (2.64, cruza), (3.2, BAJA)])
elif PERSONAJE == 'marine':  # baja el fusil del hombro, hinca la rodilla, hace tres disparos y vuelve a echárselo al hombro. Los segundos de los disparos, en RAFAGA de poderes.ts
    porta = dict(sosten=1, manoD=V((-.20, -.31, 1.20)), codoD=V((-.8, .5, -.3)), codoI=V((.7, .1, -.7)), canon=V((.52, -.42, .74)), lomo=V((-.45, -.55, .55)))
    hinca = dict(sosten=1, pel=V((0, .02, -.50)), pyaw=-30, ppit=2, yaw=-16, pit=6, hyaw=-2, hpit=12, hrol=-10, manoD=V((-.115, -.27, 1.03)), codoD=V((-1, .25, -.35)), codoI=V((.25, .10, -1)), canon=V((.03, -1, .03)), lomo=V((0, 0, 1)), pieI=V((.14, -.42, 0)), pieIy=0, pieD=V((-.17, .40, .02)), pieDy=-24, talD=66)
    tiro = {**hinca, 'pit': 2, 'manoD': V((-.115, -.235, 1.043)), 'canon': V((.03, -1, .085))}
    hacer('ataque', 2.9, [(0, BAJA), (.30, pose(**porta, pel=V((0, .02, -.06)))), (.78, pose(**{**hinca, 'pel': V((0, .02, -.515))})), (1.0, pose(**hinca)), *[k for t in (1.05, 1.40, 1.75) for k in ((t, pose(**hinca)), (t + .06, pose(**tiro)), (t + .24, pose(**hinca)))], (2.0, pose(**hinca)), (2.48, pose(**porta, pel=V((0, 0, -.05)))), (2.9, BAJA)])
    # los que desembarcan en el Día D: avanzan agachados con el fusil encarado y dan un tiro en cada ciclo. La velocidad, el ciclo y el segundo del tiro, en lancha.ts
    ASALTO, PASO, TIRO = 22 / 30, 2.7, 8 / 30
    def asalto(p, u):
        a = 2 * math.pi * u; c, s = math.cos(a), math.sin(a); L = PASO * ASALTO * .5 / TALLA; r = max(0, 1 - abs(u * ASALTO - TIRO - .05) / .09)  # r: el retroceso
        for l, f0, x in (('I', 0, .11), ('D', .5, -.11)):
            f = (u + f0) % 1; k = f * 2 % 1; e = k * k * (3 - 2 * k)
            p['pie' + l], p['tal' + l] = (V((x, L * (k - .5) - .03, 0)), -8 * max(0, 1 - k / .2) + 40 * max(0, (k - .5) / .5) ** 1.5) if f < .5 else (V((x, L * (.5 - e) - .03, .13 * math.sin(math.pi * k))), 40 + 16 * math.sin(math.pi * min(1, k * 1.6)) - 48 * e)
        b = math.cos(2 * (a - math.pi * .5)); p.update(pel=V((.014 * s, .05, -.26 + .014 * b)), pyaw=-14 + 5 * c, prol=2 * s, ppit=14, yaw=-20 - 5 * c, pit=21 - 4 * r, hyaw=-2, hpit=14, hrol=-10, pieDy=-14, pieIy=4,
            manoD=V((-.115, -.49 + .035 * r, 1.165 + .012 * b + .013 * r)), canon=V((.03, -1, .02 + .06 * r)))
    hacer('asalto', ASALTO, [(0, p_ := pose(**hinca)), (ASALTO, p_)], asalto, True)
elif PERSONAJE == 'rosie':  # se planta en zancada con las dos manos en la remachadora y suelta tres remaches. El primero, en el segundo que dice «impacto» en fichas.ts; los otros, cada CADENCIA de poderes.ts
    remacha = lambda k=0, **v: pose(**{**dict(sosten=1, garraI=.6, pel=V((0, -.10 + .012 * k, -.125)), pyaw=-24, ppit=5, yaw=-6, pit=9 - 2 * k, hyaw=-2, hpit=5, manoD=V((-.155, -.33 + .040 * k, 1.235 + .008 * k)), codoD=V((-.85, .55, -.15)), codoI=V((.55, .15, -1)), canon=V((.05, -1, .02 + .05 * k)), lomo=V((0, 0, 1)), pieI=V((.14, -.46, 0)), pieIy=4, pieD=V((-.175, .34, 0)), pieDy=-34, talD=20), **v})
    encara = pose(sosten=.8, garraI=.4, pel=V((0, .0, -.06)), pyaw=-16, yaw=-4, pit=4, hyaw=0, hpit=4, manoD=V((-.22, -.27, 1.17)), codoD=V((-.8, .6, -.2)), codoI=V((.7, .3, -.7)), canon=V((.10, -.90, -.28)), lomo=V((0, -.25, 1)), pieI=V((.15, -.30, .05)), talI=-8, talD=8)
    hacer('ataque', 2.3, [(0, BAJA), (.34, encara), (.66, remacha(-.3)), (.93, remacha()), *[k for i in range(3) for k in ((.95 + .15 * i, remacha()), (1.0 + .15 * i, remacha(1)))], (1.42, remacha(.15)), (1.62, remacha()), (1.96, {**encara, 'pieI': V((.155, -.25, .045))}), (2.3, BAJA)])
elif PERSONAJE in ('eisenhower', 'macarthur'):  # saca la Colt del bolsillo derecho, dispara con la izquierda aún a la espalda o en la cadera y la vuelve a guardar. El disparo, en el segundo que dice «impacto» en fichas.ts
    mete = lambda k, z=.93, **v: pose(**{**dict(pit=1, hpit=5, hyaw=-4, rol=-3, manoD=V((-.235, -.11, z)), codoD=V((-.8, .8, -.1)), lanza=V((.1, -1, .1)), dedosD=V((.10, .02, -1)), garraD=.6 + .4 * k, carga=k), **v})
    saca = pose(manoD=V((-.36, -.34, 1.10)), codoD=V((-.6, .8, -.4)), lanza=V((.05, -.35, 1)), dedosD=V((.02, -1, -.35)), garraD=1, carga=1, hyaw=2)
    apunta = dict(pel=V((0, -.05, -.05)), pyaw=22, yaw=20, pit=-1, hyaw=0, hpit=1, manoD=V((-.13, -.84, 1.45)), codoD=V((-.8, .1, -.7)), lanza=V((.03, .01, 1)), dedosD=V((.03, -1, .01)), garraD=1, carga=1, pieD=V((-.15, -.26, 0)), pieDy=-6, pieI=V((.17, .14, 0)), pieIy=44)
    tiro = {**apunta, 'pit': -4, 'yaw': 17, 'manoD': V((-.135, -.76, 1.53)), 'dedosD': V((.03, -1, .32)), 'lanza': V((.03, .32, 1))}
    hacer('ataque', 2.6, [(0, BAJA), (.24, mete(0)), (.34, mete(0, .86)), (.40, mete(1, .86)), (.54, mete(1, .97)), (.70, {**saca, 'pieD': V((-.155, -.10, .04))}), (.90, pose(**apunta)), (1.12, pose(**apunta)), (1.17, pose(**tiro)), (1.22, pose(**tiro)), (1.42, pose(**apunta)), (1.70, pose(**apunta)), (1.92, {**saca, 'pieD': V((-.155, -.10, .04))}), (2.10, mete(1, .97)), (2.20, mete(1, .86)), (2.26, mete(0, .86)), (2.36, mete(0)), (2.6, BAJA)])
elif PERSONAJE == 'baronrojo':  # señala al rival con el brazo paralelo al suelo antes de desvanecerse. Los segundos, los de rafaga() en poderes.ts, que acaba de apuntar el brazo
    dedo = dict(pel=V((0, -.03, -.03)), pyaw=8, yaw=14, pit=-2, hyaw=0, hpit=0, indice=1, garraD=1, manoD=V((-.20, -.86, 1.50)), codoD=V((-.8, .2, -.6)), lanza=V((.80, 0, .60)), dedosD=V((0, -1, 0)), pieI=V((.17, -.20, 0)), pieIy=6)
    hacer('ataque', 2.6, [(0, BAJA), (.22, pose(pel=V((0, .02, -.03)), pyaw=-14, yaw=-8, indice=.4, garraD=.8, manoD=V((-.34, -.26, 1.16)), codoD=V((-.7, .8, -.3)), lanza=V((.6, -.5, .6)), dedosD=V((-.05, -1, -.1)))), (.50, pose(**dedo)), (.60, pose(**{**dedo, 'yaw': 17})), (1.85, pose(**{**dedo, 'yaw': 16})), (2.25, pose(indice=.3, garraD=.6, manoD=V((-.36, -.34, 1.08)), lanza=V((.5, -.6, .5)), dedosD=V((0, -1, -.5)))), (2.6, BAJA)])
elif PERSONAJE == 'lezo':  # medio perfil, la pata de palo por delante y el brazo izquierdo recto. El disparo, en el segundo que dice «impacto» en fichas.ts
    planta = dict(pieI=V((.17, -.40, 0)), pieIy=4, pieD=V((-.20, .22, 0)), pieDy=-58, codoI=V((.8, .2, -.6)), hyaw=0)
    apunta = dict(planta, pel=V((0, -.08, -.06)), pyaw=-26, yaw=-20, pit=-1, hpit=1, manoI=V((.14, -.86, 1.47)), asta=V((0, .02, 1)), dedosI=V((-.02, -1, .01))); tiro = {**apunta, 'pit': -7, 'pel': V((0, -.05, -.06)), 'manoI': V((.17, -.62, 1.70)), 'dedosI': V((-.02, -1, .70)), 'asta': V((0, .70, 1))}
    levanta = pose(**{**planta, 'pieI': V((.17, -.26, .05))}, pel=V((0, .02, -.04)), pyaw=-16, yaw=-8, pit=2, hpit=2, manoI=V((.40, -.44, 1.12)), asta=V((0, -.55, .8)), dedosI=V((.05, -.9, -.6)))
    hacer('ataque', 2.5, [(0, BAJA), (.14, pose(pel=V((0, .03, -.04)), pyaw=-2, manoI=V((.43, .02, .86)))), (.36, levanta), (.60, pose(**{**apunta, 'manoI': V((.14, -.85, 1.50))})), (.74, pose(**apunta)), (1.02, pose(**apunta)), (1.09, pose(**tiro)), (1.14, pose(**tiro)), (1.34, pose(**{**apunta, 'pit': -3, 'manoI': V((.14, -.83, 1.49))})), (1.48, pose(**apunta)), (1.66, pose(**apunta)), (1.98, levanta), (2.5, BAJA)])
elif PERSONAJE == 'balduino':  # Tajo solar: de un solo arco, la hoja sube por delante hasta el hombro mientras tiende la otra mano al rival, y cae cruzada de derecha a izquierda sin pararse; aguanta el final y la vuelve a plantar
    def EN_PUÑO(vara, dedos): v, d = V(vara), V(dedos); return dict(EMPUNA(*vara, panza=v.cross(d)), dedosD=d, firme=.6)  # la hoja va con la mano y solo se inclina en ella lo que ceden los dedos
    saca = pose(**EN_PUÑO((-.10, -.80, .60), (.55, -.70, -.45)), pel=V((0, 0, -.05)), pyaw=-14, yaw=-10, manoD=V((-.24, -.42, 1.12)), codoD=V((-.9, .5, -.3)), manoI=V((.20, -.48, 1.20)), codoI=V((.8, .5, -.4)), dedosI=V((-.2, -1, 0)), garraI=.3, abreD=16, abreI=14, pieI=V((.145, -.24, .05)), talI=-10)
    levanta = {**alza, **EN_PUÑO((-.12, -.30, .95), (.35, -.92, .15)), 'pel': V((0, -.07, -.10)), 'pyaw': -24, 'yaw': -18, 'pit': 0, 'manoD': V((-.42, -.24, 1.42)), 'codoD': V((-.8, .4, -.5)), 'manoI': V((.22, -.68, 1.40)), 'pieI': V((.15, -.40, .05)), 'talI': -8}
    atras = {**alza, **EN_PUÑO((-.28, .62, .72), (.12, -.70, .70)), 'pel': V((0, -.13, -.15)), 'yaw': -24, 'pit': 0, 'manoD': V((-.44, -.10, 1.58)), 'codoD': V((-.7, .4, -.6)), 'manoI': V((.24, -.72, 1.42))}
    pasa = {**golpe, **EN_PUÑO((-.70, -.30, .65), (.75, -.62, .05)), 'pel': V((0, -.25, -.20)), 'pyaw': -8, 'yaw': 2, 'pit': 8, 'manoD': V((-.42, -.62, 1.42)), 'codoD': V((-.8, .5, -.4)), 'manoI': V((.34, -.56, 1.18)), 'codoI': V((.4, .7, -.7)), 'dedosI': V((.1, -.9, -.2)), 'pieI': V((.15, -.64, .01)), 'talD': 18}
    da = {**golpe, **EN_PUÑO((-.10, -.98, -.10), (.95, -.15, -.30)), 'manoD': V((-.08, -.84, 1.14)), 'codoD': V((-.9, .1, .25))}
    fin = {**hunde, **EN_PUÑO((.80, -.50, -.34), (.62, .60, -.50)), 'manoD': V((.24, -.64, .98)), 'codoD': V((-.8, -.2, .1))}
    queda = {**fin, 'pel': V((0, -.31, -.235)), 'yaw': 38, 'manoD': V((.25, -.62, .965))}
    hacer('ataque', 1.64, [(0, saca), (.18, levanta), (.33, atras), (.46, pasa), (.54, da), (.64, fin), (.96, queda), (1.30, {**saca, 'pel': V((0, -.10, -.08)), 'pyaw': -4, 'yaw': 4, 'pit': 3, 'manoD': V((-.16, -.48, 1.10)), 'manoI': V((.24, -.42, 1.06)), 'pieI': V((.145, -.32, .04)), 'talI': -8, 'talD': 10}), (1.64, BAJA)])  # empieza ya empuñada: llega de la carrera con la espada en alto
elif PERSONAJE == 'federico':  # Bastonazo real: coge el bastón por la caña, lo alza y lo descarga a fondo con todo el cuerpo; se queda un instante y vuelve a plantarlo
    coge = pose(**{**AGARRA, 'resbala': .26}, pel=V((0, .04, -.05)), pyaw=-16, yaw=-6, hpit=3, manoD=V((-.40, -.30, 1.16)), lanza=V((.08, -.30, 1)), vara=V((.02, -.30, 1)), manoI=V((.34, -.20, 1.02)), dedosI=V((.03, -.8, -.6)))
    pasa = {**golpe, 'pel': V((0, -.20, -.13)), 'pyaw': -8, 'yaw': 4, 'pit': 4, 'manoD': V((-.30, -.50, 1.72)), 'lanza': V((.02, -.10, 1)), 'vara': V((.02, .10, 1)), 'dedosD': V((.2, -1, .2)), 'manoI': V((.30, -.36, 1.08)), 'pieI': V((.14, -.50, .04)), 'talD': 16}
    hacer('ataque', 1.8, [(0, BAJA), (.24, coge), (.46, alza), (.54, alza), (.63, pasa), (.72, golpe), (.80, hunde), (1.10, hunde), (1.45, {**coge, 'pel': V((0, -.10, -.07)), 'pieI': V((.135, -.32, .04)), 'talI': -8, 'talD': 10}), (1.75, BAJA)])
elif PERSONAJE == 'bismarck':  # Sable de coracero: llega con el sable en la mano, lo alza sobre el hombro y cruza el tajo de derecha a izquierda hasta la cintura, en una zancada baja y ancha
    lista = pose(**SABLE_B); sube_ = pose(**{**SABLE_B, 'pel': V((-.01, 0, -.04)), 'pyaw': -14, 'yaw': -8, 'manoD': V((-.46, -.44, 1.24)), 'codoD': V((-.6, .5, -.8)), 'lanza': V((-.15, -.50, .85)), 'manoI': V((.31, -.24, .96))}); pasa = {**golpe, 'pel': V((0, -.17, -.17)), 'pyaw': -10, 'yaw': 0, 'pit': 6, 'manoD': V((-.36, -.62, 1.50)), 'codoD': V((-.9, .2, -.4)), 'lanza': V((-.05, -.55, .80)), 'manoI': V((.37, -.22, .80)), 'pieI': V((.17, -.52, .03)), 'talD': 14, 'pieD': V((-.18, .15, 0))}
    hacer('ataque', 1.7, [(0, lista), (.20, sube_), (.42, alza), (.50, alza), (.60, pasa), (.70, golpe), (.84, hunde), (1.02, hunde), (1.36, pose(**{**SABLE_B, 'manoD': V((-.30, -.52, .98))}, pel=V((0, -.14, -.10)), yaw=8, pieI=V((.17, -.36, .04)), talI=-8, talD=12)), (1.7, lista)])
elif PERSONAJE == 'capitan':  # llega con la espada en la mano y se tira a fondo
    dedos = lambda p, d: {**p, 'dedosD': V(d)}; baja, clava = (0, -.5, -.85), (-.6, -.1, -.8)  # con la hoja en línea con el antebrazo, sacar de él hacia dónde van los dedos hacía dar un bandazo a la mano
    pasa = pose(**{**E_['golpe'], 'pel': V((0, -.18, -.21)), 'pyaw': -9, 'ppit': 3, 'yaw': 3, 'pit': 4, 'manoD': V((-.30, -.62, 1.16)), 'codoD': V((-.5, .8, -.4)), 'manoI': V((.41, -.17, 1.19)), 'codoI': V((.6, .65, -.3)), 'pieI': V((.15, -.45, .03)), 'pieD': V((-.18, .18, 0)), 'talD': 11})  # el puño va por delante del hombro, que si no lo alcanza y pliega el brazo
    hacer('ataque', 1.6, [(0, dedos(guardia, baja)), (.40, dedos(alza, (0, -.1, -1))), (.50, dedos(alza, (0, -.1, -1))), (.60, dedos(pasa, (-.3, -.1, -.9))), (.70, dedos(golpe, clava)), (.95, dedos({**golpe, **E_['hunde']}, clava)), (1.28, dedos(g(pel=V((0, -.14, -.10)), pieI=V((.15, -.42, .04)), talI=-8, talD=12), baja)), (1.6, dedos(guardia, baja))])
elif PERSONAJE == 'agustina':  # Sablazo: el sable sube por delante, pasa sobre el hombro y cae de través con todo el cuerpo
    por = lambda **k: pose(**{**dict(codoD=V((-.9, .3, -.2)), asta=E_['alza']['asta'], dedosI=E_['alza']['dedosI']), **k})
    hacer('ataque', 1.6, [(0, BAJA), (.20, por(pel=V((0, .04, -.05)), pyaw=-16, yaw=-4, manoD=V((-.42, -.38, 1.22)), lanza=V((-.22, -.72, .55)), manoI=V((.33, -.28, 1.10)), codoI=V((.8, .5, -.4)))), (.42, alza), (.50, alza),
        (.60, {**golpe, 'pel': V((0, -.22, -.13)), 'yaw': 6, 'pit': 6, 'manoD': V((-.26, -.66, 1.64)), 'lanza': V((.02, -.10, 1)), 'pieI': V((.14, -.46, .03)), 'talD': 18}), (.70, golpe), (.92, hunde), (1.24, por(pel=V((0, -.12, -.08)), pieI=V((.15, -.36, .05)), talI=-8, talD=12, manoD=V((-.30, -.46, .98)), lanza=V((-.10, -.95, -.10)), manoI=V((.40, -.04, .96)), dedosI=V((.2, -.3, -1)), asta=V((-.1, -1, .2)))), (1.6, BAJA)])
elif PERSONAJE == 'guillermo':
    hacer('ataque', 1.6, [(0, guardia), (.40, alza), (.50, alza), (.58, dict(golpe, pel=V((0, -.22, -.14)), yaw=6, pit=6, manoD=V((-.26, -.62, 1.66)), lanza=V((.04, -.16, 1)), pieI=V((.133, -.50, .03)), talD=18)), (.70, golpe), (.92, hunde), (1.25, g(pel=V((0, -.12, -.08)), pieI=V((.145, -.38, .05)), talI=-8, talD=12)), (1.6, guardia)])
elif PERSONAJE == 'druida':  # Hoz de oro: se abre hacia la derecha y siega de lado con todo el cuerpo; el brazo libre se queda estirado hacia abajo
    pasa = {**golpe, 'pel': V((-.01, -.18, -.12)), 'yaw': -2, 'pyaw': -8, 'pit': 5, 'manoD': V((-.52, -.60, 1.34)), 'codoD': V((-.8, .4, -.3)), 'lanza': V((.35, .10, 1)), 'dedosD': V((-.35, -1, .05)), 'manoI': V((.37, -.25, .74)), 'pieI': V((.15, -.46, .03)), 'talD': 14}
    hacer('ataque', 1.7, [(0, BAJA), (.22, pose(pel=V((-.01, .03, -.05)), pyaw=-15, yaw=-10, manoD=V((-.50, -.22, 1.20)), codoD=V((-.8, .6, -.4)), lanza=V((-.18, .05, 1)), dedosD=V((-.3, -1, 0)), manoI=V((.33, -.17, .85)), abreD=26)), (.42, alza), (.50, alza), (.60, pasa), (.70, golpe), (.92, hunde), (1.04, {**hunde, 'yaw': 26}),
        (1.30, pose(pel=V((0, -.10, -.07)), yaw=10, pit=3, pieI=V((.12, -.34, .05)), talI=-8, talD=12, manoD=V((-.20, -.50, 1.10)), lanza=V((.30, -.45, .85)), dedosD=V((.55, -.85, -.1)), manoI=V((.34, -.08, .80)), abreD=18, abreI=5)), (1.7, BAJA)])
elif PERSONAJE == 'artemisia':
    corta = [(.58, dict(golpe, pel=V((0, -.22, -.14)), yaw=6, pit=6, manoD=V((-.26, -.62, 1.66)), lanza=V((.04, -.16, 1)), pieI=V((.133, -.50, .03)), talD=18))]
    hacer('ataque', 1.6, [(0, BAJA), *saca, (.44, alza), (.50, alza), *corta, (.70, golpe), (.92, hunde), (1.25, g(pel=V((0, -.12, -.08)), pieI=V((.145, -.38, .05)), talI=-8, talD=12)), (1.6, guardia)])
elif PERSONAJE == 'dama':  # Alza el cuenco y lo estrella contra el suelo; baja el brazo izquierdo y señala con el derecho mientras cae la luz, y junta las manos para recibir el nuevo. Los tiempos son los de estrellar() en poderes.ts, que apunta el brazo al rival
    recto = dict(pyaw=0, yaw=0, hyaw=0, pieI=V((.11, -.20, 0)))
    senala = lambda y, z: pose(**{**recto, **SUELTA(.27, -.02, .80, pel=V((0, .01, -.02)), pit=-2, hpit=-2, abreD=16, abreI=4), 'indice': 1,
        'manoD': V((-.17, y, z)), 'codoD': V((-.8, .1, -.6)), 'lanza': V((.75, 0, .65)), 'dedosD': V((0, -1, .02)), 'asta': V((.05, -1, .1)), 'dedosI': V((.08, -.10, -1)), 'codoI': V((.5, .85, -.1))})
    hacer('ataque', 3.15, [(0, BAJA), (.16, pose(pel=V((0, .02, -.07)), pit=9, hpit=8, pyaw=0, yaw=0, hyaw=0, cuenco=V((0, 0, -.02)))), (.44, pose(**recto, pel=V((0, .06, -.01)), pit=-10, hpit=-4, cuenco=V((0, -.03, .36)), abreD=12, abreI=12)), (.52, pose(**recto, pel=V((0, .07, -.01)), pit=-11, hpit=-4, cuenco=V((0, -.02, .38)), abreD=12, abreI=12)),
        (.64, pose(**recto, pel=V((0, -.08, -.10)), pit=20, hpit=10, cuenco=V((0, -.18, .02)), abreD=8, abreI=8)), (.74, pose(**recto, **SUELTA(.17, -.56, .92, pel=V((0, -.11, -.14)), pit=27, hpit=8, abreD=8, abreI=8))), (.88, pose(**recto, **SUELTA(.20, -.54, .92, pel=V((0, -.10, -.13)), pit=24, hpit=2, abreD=8, abreI=8))),
        (1.52, senala(-.70, 1.40)), (2.06, senala(-.71, 1.41)), (2.50, pose(pel=V((0, .01, -.03)), pit=4, hpit=12, hyaw=0)), (3.15, BAJA)])
elif PERSONAJE == 'hercules':  # la clava pesa: coge impulso con la cadera y la clava se queda atrás, cae en diagonal con todo el cuerpo, lo arrastra y hay que volver a echársela al hombro. Da en el `impacto` de fichas.ts
    g = lambda px, py, pz, py_, y_, pit, mano, clava, **k: pose(**{**dict(junta=1, garraI=1, pel=V((px, py, pz)), pyaw=py_, yaw=y_, pit=pit, hyaw=2, manoD=V(mano), lanza=V(clava), codoD=V((-1, .2, -.3)), codoI=V((.7, -.5, -.6))), **k})
    pies = lambda y, z, ti, td: dict(pieI=V((.17, y, z)), talI=ti, pieD=V((-.21, .14, 0)), talD=td)
    abajo = g(.02, -.32, -.25, 20, 26, 34, (.16, -.60, .79), (.56, -.60, -.54), hpit=8, **pies(-.62, 0, 0, 34))
    hacer('ataque', 2.5, [(0, BAJA), (.14, g(-.01, .03, -.10, -14, -4, 5, (-.33, -.27, 1.56), (-.08, .82, .52), junta=.35, manoI=V((.30, -.46, 1.20)))),
        (.44, g(-.05, .12, -.14, -26, -22, -2, (-.31, -.08, 1.62), (-.02, .95, .18), **pies(-.20, .05, 6, 0))), (.62, g(-.02, .03, -.12, -14, -30, -7, (-.31, -.02, 1.72), (.06, .86, -.30), **pies(-.46, .09, -12, 4))),
        (.76, g(0, -.18, -.15, 8, -20, -2, (-.24, -.22, 1.88), (.02, .97, .10), **pies(-.62, 0, 0, 14))), (.86, g(0, -.27, -.17, 14, 2, 13, (-.11, -.66, 1.62), (-.06, .02, 1), **pies(-.62, 0, 0, 24))),
        (.96, g(0, -.34, -.22, 18, 18, 28, (-.02, -.82, 1.06), (.08, -.98, -.12), hpit=6, **pies(-.62, 0, 0, 34))), (1.05, g(.02, -.36, -.26, 22, 28, 35, (.12, -.70, .82), (.42, -.74, -.52), hpit=12, **pies(-.62, 0, 0, 38))),
        (1.18, g(.03, -.35, -.29, 23, 31, 39, (.19, -.60, .74), (.62, -.50, -.60), hpit=14, **pies(-.62, 0, 0, 38))), (1.34, abajo),
        (1.50, g(.01, -.29, -.23, 16, 20, 31, (.12, -.60, .80), (.48, -.66, -.55), hpit=5, **pies(-.62, 0, 0, 28))), (1.76, g(-.02, -.12, -.13, 0, 0, 10, (-.14, -.58, .98), (.10, -.95, -.10), **pies(-.52, .05, -8, 10))),
        (1.98, g(-.02, -.01, -.10, -14, -8, -4, (-.33, -.42, 1.36), (-.06, -.30, .95), junta=.9, **pies(-.26, .03, -6, 0))), (2.16, g(-.01, .02, -.09, -14, 0, 0, (-.36, -.32, 1.58), (-.08, .62, .75), junta=0, garraI=.5, manoI=V((.32, -.34, 1.14)))), (2.5, BAJA)])
    # El segundo golpe sigue desde donde quedó el primero, en el REMATE de poderes.ts: la inercia le sube la clava al otro hombro y vuelve a caer, de izquierda a derecha
    hacer('remate', 2.7, [(0, abajo), (.20, g(.03, -.22, -.21, 20, 26, 22, (.20, -.60, .92), (.55, -.80, -.10), **pies(-.62, 0, 0, 24))),
        (.38, g(.04, -.10, -.16, 18, 24, 8, (.22, -.54, 1.20), (.46, -.55, .66), **pies(-.62, 0, 0, 14))), (.54, g(.05, .0, -.14, 18, 26, 0, (.22, -.42, 1.46), (.36, .08, .92), **pies(-.62, .02, -5, 6))),
        (.70, g(.04, .05, -.14, 18, 26, -5, (.20, -.30, 1.68), (.26, .74, .60), codoI=V((1, .1, -.2)), **pies(-.62, .03, -8, 4))), (.84, g(.03, -.02, -.13, 14, 22, -5, (.16, -.28, 1.82), (.10, .96, .22), codoI=V((1, .2, -.1)), **pies(-.62, .02, -4, 8))),
        (.96, g(.02, -.14, -.14, 6, 14, -3, (.12, -.34, 1.86), (.04, .97, .08), codoI=V((1, .2, -.1)), **pies(-.62, 0, 0, 14))), (1.07, g(0, -.26, -.17, -4, -2, 14, (.02, -.68, 1.60), (.08, .05, 1), **pies(-.62, 0, 0, 24))), (1.18, g(0, -.34, -.23, -8, -16, 30, (-.06, -.82, 1.05), (-.08, -.98, -.12), hpit=6, **pies(-.62, 0, 0, 34))),
        (1.28, g(-.02, -.35, -.27, -10, -24, 37, (-.20, -.68, .80), (-.42, -.74, -.52), hpit=12, **pies(-.62, 0, 0, 36))), (1.42, g(-.03, -.34, -.29, -11, -27, 40, (-.26, -.60, .73), (-.58, -.55, -.60), hpit=14, **pies(-.62, 0, 0, 36))),
        (1.60, g(-.02, -.31, -.25, -10, -23, 34, (-.24, -.60, .79), (-.50, -.64, -.54), hpit=8, **pies(-.62, 0, 0, 32))), (1.90, g(-.03, -.12, -.14, -12, -12, 10, (-.32, -.52, 1.02), (-.20, -.92, .05), junta=.6, **pies(-.52, .05, -8, 10))),
        (2.12, g(-.02, -.01, -.10, -14, -6, -3, (-.36, -.42, 1.36), (-.08, -.30, .95), junta=0, garraI=.5, manoI=V((.30, -.38, 1.10)), **pies(-.26, .03, -6, 0))), (2.32, g(-.01, .02, -.09, -14, 0, 0, (-.36, -.32, 1.58), (-.08, .62, .75), junta=0, garraI=.5, manoI=V((.36, -.24, 1.02)))), (2.7, BAJA)])
elif PERSONAJE == 'isabel': hacer('ataque', 1.9, [(0, BAJA), (.36, alza), (.46, alza), (.64, golpe), (1.30, hunde), (1.9, BAJA)])  # Mandato real: alza el cetro, extiende el brazo y sostiene la punta hacia el rival
else: hacer('ataque', 1.6, [(0, calada if PERSONAJE == 'tercio' else BAJA), *sube, (.42, alza), (.52, alza), *corta, (.70, golpe), (.92, hunde), (1.25, vuelve), (1.6, BAJA)])
if PERSONAJE == 'aquiles':
    herido = pose(pel=V((-.02, .15, -.08)), pyaw=-26, ppit=-6, yaw=-14, pit=-13, rol=6, hyaw=-18, hpit=-12, manoD=V((-.56, .08, 1.24)), lanza=V((-.22, .10, 1)), manoI=V((.42, -.20, 1.32)), escudo=V((.5, -.85, .2)), talI=-10, pieI=V((.15, -.17, 0)))
    encoge = pose(pel=V((0, .08, -.10)), pyaw=-20, yaw=2, pit=12, hpit=12, manoI=V((.28, -.36, 1.24)), escudo=V((.35, -.93, .1)))
elif E_:
    herido = pose(pel=V((-.02, .15, -.07)), pyaw=-24, ppit=-6, yaw=-14, pit=-13, rol=6, hyaw=-18, hpit=-12, talI=-10, manoD=BASE['manoD'] + (V((-.10, .16, .06)) if PERSONAJE != 'balduino' else V((-.02, .02, 0))), manoI=BASE['manoI'] + V((.04, .10, .08)))
    encoge = pose(pel=V((0, .08, -.09)), pyaw=-18, yaw=2, pit=12, hpit=12)
else:
    herido = pose(pel=V((-.02, .14, -.07)), pyaw=-24, ppit=-6, yaw=-14, pit=-13, rol=6, hyaw=-18, hpit=-12, manoD=V((-.42, .02, .90)), lanza=V((-.10, -.85, -.50)), manoI=V((.40, .02, 1.17)), asta=V((-.06, .22, 1)), talI=-10)
    encoge = pose(pel=V((0, .07, -.09)), pyaw=-18, yaw=2, pit=12, hpit=12, manoD=V((-.30, -.10, .86)), lanza=V((.15, -.85, -.50)))
if PERSONAJE == 'guillermo': herido.update(vpos=V((-.24, -.20, .955)), veje=V((0, -.20, -1)))  # el sable cede con él
hacer('golpe', .9, [(0, BAJA), (.13, herido), (.26, herido), (.52, encoge), (.9, BAJA)])

# --- lo común a los diez: aturdido, derrota y victoria
def aturde(p, u):
    a = 2 * math.pi * u; c, d = math.cos(a), math.sin(a)
    if 'ala' in p: p.update(ala=-16 + 3 * d, pliega=30)
    p.update(pel=p['pel'] + V((.035 * d, 0, -.05)), pit=p['pit'] + 16 + 3 * c, rol=7 * d, hyaw=14 * c, hpit=26 + 6 * math.sin(2 * a), prol=2 * d)
    for k, x in (('manoD', -.36), ('manoI', .34)):
        if not (k == 'manoI' and (p['escudo'] or p.get('asta')) or k == 'manoD' and PERSONAJE in HUMANOS): p[k] = V((x, -.16 + .03 * c, 1.0 + .015 * d))
hacer('aturdido', 2., [(0, BAJA), (2., BAJA)], aturde, True)
ROD = dict(espalda=0, pel=V((0, -.02, -.46)), pit=14, hpit=20, pieD=V((-.15, .42, .02)), pieI=V((.15, .40, .02)), pieDy=-6, pieIy=6, talD=72, talI=72, manoD=V((-.40, -.18, .72)), manoI=V((.38, -.18, .72)))
PLANO = dict(escudo=V((.3, -.1, 1)) if BASE['escudo'] else None, lanza=V((.35, -.94, .02)) if BASE['lanza'] else None, **({'asta': V((-.10, -.98, .10))} if BASE.get('asta') else {}))
SUELO = {**ROD, **PLANO, **dict(pel=V((0, 0, -.83)), pyaw=0, yaw=0, ppit=84, pit=2, hyaw=-34, hpit=78, tumba=1.4, pieD=V((-.16, .84, .02)), pieI=V((.17, .84, .02)), pieDy=-14, pieIy=14, talD=82, talI=82,
                                manoD=V((-.46, -.62, .055)), manoI=V((.44, -.56, .055)), codoD=V((-1, .2, .3)), codoI=V((1, .2, .3)))}
if PERSONAJE in HUMANOS: ROD.update(lanza=V((.35, -.94, .25)))  # al caer de rodillas levanta la punta para no clavarla en el suelo
if PERSONAJE == 'cleopatra': ROD.update(manoI=V((.42, -.30, .80)), asta=V((.10, .10, 1))); SUELO.update(asta=V((-.75, -.65, .08)))
if PERSONAJE == 'isabel': ROD.update(manoD=V((-.48, -.30, .80)), lanza=V((-.30, -.75, .55)), abreD=30, abreI=20)  # el cetro, por fuera de la falda
if PERSONAJE == 'artemisia': ROD.update(ladea=44, abre=14); SUELO.update(pomo=0, ladea=2, abre=60)  # la vaina no se clava en el suelo
if PERSONAJE == 'marine': ROD.update(canon=V((.35, -.94, .20)), lomo=V((0, 0, 1))); SUELO.update(canon=V((.35, -.94, .02)), lomo=V((.90, .35, .1)))
if PERSONAJE == 'rosie': ROD.update(canon=V((.35, -.94, .10)), lomo=V((0, 0, 1)), garraI=.4); SUELO.update(canon=V((.35, -.94, .02)), lomo=V((.90, .35, .1)), garraI=.3)
if PERSONAJE == 'lezo': ROD.update(ladea=44, abre=10); SUELO.update(ladea=2, abre=60, asta=V((-.9, -.1, .3)), dedosI=V((.1, -1, 0)))  # la mano no suelta el pomo ni al caer
if PERSONAJE == 'capitan': ROD.update(ladea=44, abre=14, asta=V((-.3, -.9, .2)), garra=.4); SUELO.update(ladea=2, abre=60, asta=V((-.8, -.6, .1)), garra=.3)
if PERSONAJE == 'guillermo': ROD.update(vpos=V((-.26, -.40, .74)), veje=V((.05, -.65, -.75))); SUELO.update(vpos=V((-.40, -.80, .06)), veje=V((.25, -.97, -.02)), vfilo=V((-1, -.2, .1)), asta=V((-.8, -.6, .1)), dedosI=V((.3, -1, 0)))  # cae apoyado en el sable
if PERSONAJE == 'federico': ROD.update(AGARRA, resbala=.10, lanza=V((.45, -.80, .35)), vara=V((.45, -.80, .35)), manoD=V((-.40, -.34, .74))); SUELO.update(AGARRA, resbala=.10, lanza=V((.35, -.94, .02)), vara=V((.35, -.94, .02)))
if PERSONAJE == 'balduino': ROD.update({k: BASE[k] for k in ('lanza', 'manoD', 'manoI')}, pit=20, hpit=26); SUELO.update(EMPUNA(.35, -.94, .02, panza=V((0, 0, 1))), garraI=.3, asta=V((-.10, -.98, .10)), dedosI=V((.1, -1, 0)), dedosD=V((.1, -1, 0)))  # cae de rodillas sobre la espada
if PERSONAJE == 'bismarck': ROD.update(SABLE_B, natD=0, manoD=V((-.42, -.34, .76)), lanza=V((.30, -.90, .05)), vara=V((.30, -.90, .05)), manoI=V((.38, -.18, .72))); SUELO.update(SABLE_B, manoD=V((-.46, -.62, .055)), codoD=V((-1, .2, .3)), lanza=V((.35, -.94, .02)), vara=V((.35, -.94, .02)), manoI=V((.44, -.56, .055)), codoI=V((1, .2, .3)))
if 'ala' in BASE: ROD.update(ala=-12); SUELO.update(ala=-24, pliega=4)
if PERSONAJE == 'ishtar': ROD.update(abre=.25, manoI=V((.42, -.34, .74)), asta=V((-.25, -.95, .10))); SUELO.update(abre=.55, ala=-6, manoI=V((.50, -.50, .06)), asta=V((-.5, -.85, .02)))
hacer('derrota', 1.6, [(0, BAJA), (.16, herido), (.30, herido), (.68, pose(**ROD)), (.80, pose(**ROD)), (1.18, pose(**SUELO)), (1.6, pose(**SUELO))])
CON_ESCUDO, CON_ARCO = dict(manoI=V((.58, -.22, 1.30)), codoI=V((.7, .7, -.5)), escudo=V((.75, -.6, .25))), dict(manoD=V((-.42, -.05, 1.02)), codoD=BASE['codoD'], manoI=V((.36, -.14, 1.98)), codoI=V((1, .1, -.3)), asta=V((.12, -.1, 1)))
arr = lambda **k: pose(**{**dict(pel=V((0, 0, -.01)), pyaw=-10, yaw=2, pit=-9, hyaw=0, hpit=-14, manoD=V((-.36, -.12, 2.02)), codoD=V((-1, .1, -.3)), lanza=BASE['lanza'] and V((-.10, -.12, 1))), **k})
FESTEJO = dict(jaguar=dict(manoI=V((.58, -.22, 1.34)), codoI=V((.7, .7, -.5)), escudo=V((.75, -.6, .25))),
               juana=dict(manoI=V((.34, -.22, 1.72)), asta=V((.05, .02, 1)), viento=12), cleopatra=dict(manoD=BASE['manoD'], codoD=BASE['codoD'], lanza=BASE['lanza'], manoI=V((.34, -.22, 1.60)), codoI=V((.7, .1, -.7)), asta=V((.05, .02, 1))), samurai=dict(manoD=V((-.20, -.14, 2.04)), lanza=V((.10, .05, 1))), medusa=dict(manoD=BASE['manoD'], codoD=BASE['codoD'], manoI=V((.42, -.36, 1.50)), codoI=V((.8, .4, -.5)), pel=V((-.035, .02, -.012)), prol=7, yaw=12, pit=-4, hyaw=6, hpit=-5, hrol=6),
               wukong=dict(manoD=V((-.24, -.14, 1.94)), lanza=V((1, -.05, .08))), valquiria=dict(ala=34, pliega=0), zeus=dict(manoD=V((-.44, -.10, 2.02)), codoD=V((-.8, .2, -.6)), lanza=V((-.15, 1, .20))),
               tomoe=(dos_ := dict(manoD=V((-.24, -.14, 1.80)), lanza=V((.62, -.05, .78)))), guanyu=dos_, amaterasu=(manos := dict(manoI=V((.40, -.12, 1.98)), codoI=V((1, .1, -.3)))), morrigan=manos, momia=manos, musashi=dict(manoI=V((.40, -.12, 1.96)), codoI=V((1, .1, -.3)), asta=V((.10, -.12, 1))),
               capitan=dict(manoD=V((-.40, -.24, 1.86)), codoD=V((-.9, .2, -.4)), lanza=V((-.04, -.10, 1))), anubis=dict(manoD=V((-.42, -.34, 1.66)), codoD=V((-.8, .3, -.5)), lanza=V((-.04, -.06, 1)), manoI=BASE['manoI'], codoI=BASE['codoI'], hpit=-8),
               isis=dict(manoD=V((-.44, -.34, 1.62)), codoD=V((-.8, .3, -.5)), lanza=V((-.04, -.06, 1)), manoI=V((.44, -.30, 1.56)), codoI=V((.8, .3, -.5))),
               atenea=dict(manoD=V((-.46, -.32, 1.66)), codoD=V((-.8, .3, -.5)), lanza=V((-.04, -.04, 1)), manoI=V((.42, -.30, 1.34)), codoI=V((.8, .5, -.5)), escudo=V((.70, -.68, .2))),
               quijote=dict(boca=1, manoD=V((-.44, -.24, 1.84)), codoD=V((-.9, .2, -.4)), lanza=V((-.05, -.05, 1)), manoI=V((.42, -.32, 1.30)), codoI=V((.8, .5, -.4)), escudo=V((.70, -.70, .12))),
               leonidas=dict(manoD=V((-.44, -.26, 1.80)), codoD=V((-.9, .2, -.4)), lanza=V((-.04, -.04, 1)), manoI=V((.34, -.40, 1.26)), codoI=V((.8, .6, -.4)), escudo=V((.50, -.86, .12))),
               druida=dict(manoD=V((-.42, -.24, 1.80)), codoD=V((-.9, .2, -.4)), lanza=V((-.06, -.06, 1)), dedosD=V((.5, -.8, 0)), manoI=V((.42, -.30, 1.30)), codoI=V((.8, .5, -.5)), dedosI=V((.4, -.8, .4)), asta=V((-.3, .3, 1)), abreD=40, abreI=26),
               bismarck=dict(SABLE_B, manoD=V((-.42, -.22, 1.82)), codoD=V((-.9, .2, -.4)), lanza=V((-.05, -.06, 1))),
               lezo=dict(codoD=BASE['codoD'], manoI=V((.40, -.24, 1.92)), codoI=V((.9, .1, -.4)), asta=V((-.1, .9, .3)), dedosI=V((.05, -.3, 1))),
               tercio=dict(manoD=V((-.43, -.28, 1.66)), codoD=V((-.8, .4, -.5)), lanza=V((-.03, -.03, 1)), manoI=V((.40, -.14, 1.94)), codoI=V((1, .1, -.3)), asta=V((-.05, -.12, 1))),
               hefesto=dict(manoD=V((-.40, -.20, 1.84)), codoD=V((-.9, .2, -.4)), lanza=V((-.04, -.10, 1)), manoI=V((.44, -.34, 1.30)), codoI=V((.7, .6, -.4)), asta=V((.05, -.10, 1))),
               rosie=dict(manoI=BASE['manoI'], codoI=BASE['codoI'], canon=V((.10, -.15, 1)), lomo=V((0, 1, .1)), manoD=V((-.36, -.20, 1.86))), ishtar=dict(CON_ARCO, abre=1, manoD=V((-.40, -.02, .90)), garraI=1), federico=dict(AGARRA, manoD=V((-.40, -.24, 1.80)), codoD=V((-.9, .2, -.4)), lanza=V((-.04, -.14, 1)), vara=V((-.04, -.14, 1)), manoI=BASE['manoI'], codoI=BASE['codoI'], asta=BASE.get('asta'), dedosI=BASE.get('dedosI')), balduino=(al_cielo := dict(EMPUNA(-.06, -.10, 1, panza=V((-.85, -.5, 0))), manoD=V((-.36, -.20, 1.86)), codoD=V((-.9, .2, -.4)), dedosD=V((.6, -.8, .2)), manoI=V((.46, -.34, 1.30)), codoI=V((.8, .5, -.5)), asta=V((-.2, -.2, 1)), dedosI=V((.4, -.9, .2)), garraI=.12, abreD=40, abreI=20)) if PERSONAJE == 'balduino' else {}, luis=dict(lanza=V((.10, .12, -1))), brigada=(rifle := dict(manoD=V((-.22, -.16, 1.66)), lanza=V((.60, -.05, .78)))), marine=dict(manoD=V((-.26, -.14, 1.80)), canon=V((.16, -.10, 1)), lomo=V((0, -1, 0)), manoI=BASE['manoI'], codoI=BASE['codoI']), jenizaro=rifle, godofredo=(alto_ := dict(manoD=V((-.10, -.14, 2.02)), lanza=V((.06, .05, 1)))), varego=alto_, lincoln=alto_,
               **{n: manos for n in 'khutulun derviche rasputin'.split()})
if CUELGA.get(PERSONAJE) or PERSONAJE in 'richelieu matasanos suntzu ciro justiniano enheduanna ana wallada hildegarda averroes'.split(): FESTEJO[PERSONAJE] = {}
if PERSONAJE == 'dama': FESTEJO['dama'] = dict(cuenco=V((0, -.12, .17)))  # alza la ofrenda sin taparse la cara
arriba = arr(**FESTEJO.get(PERSONAJE, CON_ESCUDO if BASE['escudo'] else CON_ARCO if BASE.get('asta') and not BASE['lanza'] else {})); abajo = dict(arriba); abajo.update(pel=V((0, .02, -.05)), pit=-3, hpit=-6, **{k: arriba[k] - V((0, .02, .20)) for k in ('manoD', 'manoI') if (PERSONAJE, k) not in (('medusa', 'manoD'), ('cleopatra', 'manoD'))})  # Medusa no se quita la mano de la cadera, y Cleopatra celebra con el cetro
if PERSONAJE == 'artemisia':
    arriba, abajo = ({**p_, **FUERA} for p_ in (arriba, abajo)); hacer('victoria', 2.8, [(0, BAJA), *saca, (.60, arriba), (.82, abajo), (1.12, arriba), (1.44, abajo), (1.76, arriba), (2.0, arriba), *mete(2.32)])
elif PERSONAJE == 'guillermo':
    arriba, abajo = ({**p_, **BLANDE} for p_ in (arriba, abajo)); hacer('victoria', 3.7, [(0, BAJA), *saca, (.98, arriba), (1.20, abajo), (1.50, arriba), (1.82, abajo), (2.14, arriba), (2.4, arriba), *mete(2.65)])
else: hacer('victoria', 2.4, [(0, BAJA), *sube, (.50, arriba), (.72, abajo), (1.02, arriba), (1.34, abajo), (1.66, arriba), (1.92, arriba), *[(2.16, p_) for _, p_ in sube], (2.4, BAJA)])

# --- habilidades especiales: el nombre de la animación es el id de la habilidad en src/reglas/heroes.ts. El momento del impacto está en main.ts
FONDO = dict(pel=V((0, -.40, -.21)), pyaw=8, ppit=10, yaw=22, pit=14, hyaw=2, hpit=6, pieI=V((.13, -.68, 0)), pieIy=4, talD=34)  # zancada larga
def forja(alza, **k):
    """Postura junto al yunque; alza lleva el martillo de encima del metal (0) a encima del hombro (1)."""
    m = lambda a, b: a + (b - a) * alza
    return pose(**{**dict(pel=V((0, m(-.12, -.04), m(-.12, -.06))), pyaw=m(4, -14), ppit=5, yaw=m(14, -6), pit=m(18, 6), hyaw=0, hpit=10, pieI=V((.18, -.34, 0)), talD=10,
        manoD=m(V((-.12, -.74, .88)), V((-.38, -.16, 1.62))), codoD=V((-.95, .3, -.1)), lanza=m(V((.08, -.93, .34)), V((.02, .12, .98))), manoI=m(V((.30, -.76, .98)), V((.28, -.76, 1.00))), codoI=V((.8, .5, -.3)), asta=V((-.45, -.82, -.30))), **k})
aparta = dict(manoI=V((.52, -.28, 1.08)), codoI=V((.7, .7, -.2)), asta=V((.15, -.55, .80)))  # las tenazas, fuera de donde cae el yunque
def traquetea(p, u):
    """Los botes del carro: flexiona las rodillas y cabecea al paso del galope."""
    t = u * 4.4; k = paso_(1.12, 1.22, t) * (1 - paso_(3.9, 3.98, t)); a = 2 * math.pi * t / .45
    p['pel'] = p['pel'] + V((.022 * math.sin(a / 2), .015 * math.sin(a), k * .038 * math.sin(a))) * k; p['pit'] += k * 5 * math.sin(a - .8); p['rol'] += k * 4 * math.sin(a / 2); p['hpit'] -= k * 3 * math.sin(a - .8)
    p['manoI'] = p['manoI'] + V((0, .03 * math.sin(a), .025 * math.sin(a - .5))) * k; p['manoD'] = p['manoD'] + V((.02 * math.sin(a / 2), 0, .045 * math.sin(a - .9))) * k
paso_ = lambda a, b, x: max(0, min(1, (x - a) / (b - a)))
def andanada():
    cuelga = dict(pomo=0, garraD=.30); sin = dict(cuelga, pistola=0); tuerce = dict(pyaw=28, yaw=-44, hyaw=2, codoI=V((.8, -.8, .1))); coge = dict(sin, **tuerce, ladea=30, abre=0, pit=9, hpit=12, ase=1, saca=0)
    mano = dict(sin, blande=1, manoI=V((.16, -.62, 1.52)), codoI=V((.9, .1, -.5)), asta=V((-.10, -.25, 1)), dedosI=V((-.3, -1, 0)), ladea=6); abre_ = dict(pieI=V((.17, -.34, 0)), pieD=V((-.19, .18, 0)), pieDy=-50)
    punta = lambda **k: pose(**{**mano, **abre_, **dict(apunta=1, pel=V((0, -.08, -.06)), pyaw=-24, yaw=-18, pit=1, hyaw=0, hpit=0, manoI=V((.14, -.84, 1.45)), asta=V((-.02, -1, .05)), dedosI=V((0, -.5, -1))), **k})
    alto = pose(**{**mano, **abre_, 'manoI': V((.34, -.30, 1.86)), 'asta': V((-.05, .25, 1)), 'dedosI': V((-.1, -1, .2))}, pyaw=-16, yaw=-8, pit=-6, hyaw=0, hpit=-4)
    faja = dict(guarda=1, pit=3, hpit=10, codoI=V((1, .4, -.2)))
    return [(0, BAJA), (.34, pose(**faja)), (.42, pose(**faja)), (.48, pose(**faja, pistola=0)), (.58, pose(**{**faja, 'guarda': .6}, pistola=0, garraI=.35, pomo=.9)), (.86, pose(**{**coge, 'garraI': .5})), (.96, pose(**coge)),
        (1.22, pose(**{**coge, 'saca': .50, 'pit': 0, 'hpit': 2})), (1.46, pose(**{**mano, **tuerce, 'pyaw': 8, 'yaw': 4})), (1.74, alto), (1.88, alto), (2.08, punta()), (2.20, punta(manoI=V((.14, -.86, 1.43)))), (2.40, punta()), (3.10, punta(pit=2)), (4.40, punta()),
        (4.70, pose(**{**mano, **tuerce, 'pyaw': 4, 'yaw': 2})), (4.92, pose(**{**coge, 'saca': .50, 'pit': 2})), (5.22, pose(**coge)), (5.30, pose(**{**coge, 'garraI': .4})), (5.64, pose(**faja, pistola=0, garraI=.5, pomo=.7)), (5.72, pose(**faja, pistola=0)), (5.80, pose(**faja)), (5.92, pose(**faja)), (6.70, BAJA)]
TORRE = dict(senala=1, pel=V((0, 0, -.02)), pyaw=0, yaw=-6, pit=2, hyaw=0, hpit=0, manoD=V((-.32, -.22, 1.12)), codoD=V((-1, .3, .1)), lanza=V((.5, -.8, .1)), dedosD=V((.1, -.4, -1)), manoI=V((.22, -.78, 1.47)), codoI=V((.8, .1, -.6)), asta=V((-.2, 0, 1)), dedosI=V((-.02, -1, .03)), pieI=V((.11, 0, 0)), pieD=V((-.11, 0, 0)), pieIy=0, pieDy=0)  # Patton asomado a la escotilla
VIAJA = dict(senala=0, yaw=0, manoI=V((.30, -.25, 1.29)), codoI=V((1, .3, -.1)), asta=V((-1, -.1, 0)), dedosI=V((.25, -1, -.25)), garraI=.35)  # de camino, con la izquierda en el brocal
izar = lambda k, **m: pose(**{**dict(cogeD=k, cogeI=k, porD=1.30, porI=1.76, sitio=V((0, 0, 0)), mio=1, zurdo=1, retraso=0, llega=1.34, lejos=LEJOS), **m}); IZA = izar(0)
AGACHA = dict(colgado=1, suelta=1, pyaw=14, yaw=8, hyaw=6, hpit=16, codoD=V((-.8, .5, 0)), codoI=V((.9, .4, 0)), pieI=V((.20, -.26, 0)), pieIy=10, pieD=V((-.20, .20, 0)), pieDy=-24, talD=16)
EMPUJA = dict(colgado=1, suelta=1, pyaw=8, yaw=10, hyaw=4, codoD=V((-.7, .6, -.5)), codoI=V((.8, .5, -.3)), pieI=V((.17, -.34, 0)), pieIy=6, pieD=V((-.18, .44, 0)), pieDy=-20, talD=30)
def reloj(de, dur): return lambda p, u: p.update(reloj=de + dur * u)
# Los otros cinco del monumento: su sitio, dónde cogen el asta con cada mano, cómo están agachados y erguidos (cadera e inclinación del tronco), la pierna de delante y lo que tardan. Llegan en el 1,7 del que la alza; escolta.ts los pone en los mismos sitios
MONUMENTO = [(V((.54, -.36, 0)), .66, .30, (.04, -.52, 46), (.02, -.46, 42), 1, .10), (V((.56, .22, 0)), 1.90, 1.46, (.06, -.34, 36), (-.12, -.17, 32), -1, .04), (V((-.10, .50, 0)), 1.78, 2.18, (.05, -.30, 34), (-.16, -.14, 30), 1, .13),
             (V((.58, .84, 0)), 2.42, 2.06, (.05, -.22, 28), (-.24, -.13, 30), 1, .0), (V((-.02, 1.16, 0)), 2.28, 2.52, (.02, -.18, 28), (-.36, -.14, 36), -1, .08)]
def monumento(sitio, porD, porI, bajo, alto_, pierna, r):
    def en_(c, k=1, rol=0):
        y_, z, pit = (a + (b - a) * c for a, b in zip(alto_, bajo)); atras, delante = (V((.18, .50, 0)), V((-.17, -.26, 0))) if pierna > 0 else (V((.17, -.30, 0)), V((-.18, .50, 0)))
        return izar(k, mio=0, zurdo=pierna < 0, retraso=r, llega=1.72, lejos=.24, sitio=sitio, porD=porD, porI=porI, colgado=1, suelta=1, manoD=V((-.20, -.42, 1.0 + z)), manoI=V((.20, -.42, 1.0 + z)), pel=V((0, y_, z)), pyaw=3 * rol, yaw=-4 * rol, pit=pit, rol=3 * rol, hyaw=0, hpit=-pit * .55 - 14 * (1 - c), codoD=V((-.8, .5, -.4)), codoI=V((.8, .5, -.4)), pieI=atras, pieD=delante, pieIy=10, pieDy=-10, talI=34 if pierna > 0 else 0, talD=0 if pierna > 0 else 34)
    return [(max(0, t + r - 1.7), en_(c, k, rol * pierna)) for t, c, k, rol in ((1.6, .75, 0, 0), (1.8, .75, .1, 0), (2.08, .95, 1, 0), (2.33, 1.15, 1, .5), (2.80, .50, 1, -1), (3.06, .64, 1, -.6), (3.21, .78, 1, .4), (3.70, 0, 1, 1), (3.90, .17, 1, .2), (4.25, .02, 1, 0), (4.8, .10, 1, -.3), (5.3, .04, 1, 0))]
ORDENA = dict(apunta=1, resbala_b=.30, pel=V((0, -.18, -.08)), pyaw=2, yaw=22, pit=4, hyaw=0, hpit=-4, codoD=V((-1, .2, -.3)), lanza=V((.10, -1, .16)), manoI=V((.36, .02, .86)), codoI=V((.6, .9, 0)), asta=V((.05, -1, .15)), pieI=V((.15, -.42, 0)), pieIy=6, talD=14)
ENCARA = dict(pel=V((0, .0, -.05)), pyaw=-36, yaw=-22, pit=2, rol=0, hyaw=0, hpit=6, hrol=-8, sep=.52, manoD=V((-.075, -.18, 1.50)), codoD=V((-1, .1, -.15)), lanza=V((0, -1, .01)), codoI=V((.5, .1, -1)), pieI=V((.11, -.30, 0)), pieIy=0, pieD=V((-.15, .20, 0)), pieDy=-60)
APUNTA_G = dict(ENCARA, junta=1, garraI=.85, dedosI=V((-1, -.1, .05)), panza=V((0, 0, -1)), pieI=V((.11, -.20, 0)), pieD=V((-.13, .16, 0)))
def mando(**k): return pose(**{**dict(pyaw=-4, yaw=-8, pit=1, hyaw=4, hpit=0, pel=V((0, -.02, -.02)), manoI=V((.11, -.70, 1.47)), codoI=V((.8, .2, -.7)), asta=V((.05, .03, 1)), dedosI=V((-.03, -1, .02)), senala=1, garraI=.95, pieI=V((.13, -.20, 0)), pieIy=8), **k})
# Agustina junto al cañón, que canon.ts pone ante ella. Las manos van en metros: el oído del cañón queda en OIDO. Los antebrazos pasan siempre por delante del cuerpo
# Don Quijote sobre Rocinante. Va en metros: el asiento y los estribos están donde los pone rocinante.py
en_m = lambda x, y, z: V((x, y, z)) / TALLA
SILLA = dict(boca=.2, pel=en_m(0, .06, .565), pyaw=0, ppit=4, yaw=-6, pit=6, hyaw=4, hpit=-4, pieI=en_m(.325, .10, .885), pieIy=10, talI=-6, pieD=en_m(-.325, .10, .885), pieDy=-10, talD=-6,
             manoD=en_m(-.50, -.24, 1.80), codoD=V((-.7, .7, -.4)), lanza=V((-.22, -.30, 1)), manoI=en_m(.20, -.33, 1.80), codoI=V((.8, .6, -.4)), escudo=V((.88, -.45, .10)))
RISTRE = dict(SILLA, boca=1, ppit=12, pit=22, yaw=-14, hyaw=8, hpit=-22, manoD=en_m(-.45, -.24, 1.63), codoD=V((-.8, .7, .2)), lanza=V((-.10, -1, -.02)), manoI=en_m(.24, -.38, 1.82))
def gigantes():
    """Ve un gigante, lo señala con la lanza y se desvanece; vuelve a caballo, enristra, alancea al rival al pasar y el encontronazo lo echa hacia atrás. Los tiempos son los de quijote() en poderes.ts"""
    ve = dict(pel=V((0, .04, -.04)), pyaw=-20, yaw=-4, pit=-8, hyaw=2, hpit=-12, boca=.8, manoD=V((-.46, -.20, 1.20)), manoI=V((.44, -.34, 1.26)))
    reta = dict(pel=V((0, -.14, -.10)), pyaw=-6, yaw=20, pit=4, hyaw=0, hpit=-6, boca=1, manoD=V((-.36, -.56, 1.16)), codoD=V((-1, .3, .3)), lanza=V((.04, -1, .30)), manoI=V((.44, -.16, 1.12)), pieI=V((.14, -.40, 0)), talD=14)
    clava = dict(RISTRE, yaw=4, pit=28, hpit=-24, manoD=en_m(-.43, -.50, 1.64), codoD=V((-1, .4, .4)), lanza=V((-.13, -1, -.08))); cede = dict(RISTRE, yaw=-30, pit=10, hpit=-10, manoD=en_m(-.56, -.04, 1.66), lanza=V((-.32, -1, .05)))
    vuelca = dict(SILLA, boca=1, ppit=-8, yaw=-20, pit=-20, rol=8, hyaw=-10, hpit=-14, manoD=en_m(-.58, -.10, 2.05), codoD=V((-.8, .6, -.2)), lanza=V((-.35, -.15, 1)), manoI=en_m(.42, -.30, 1.98))
    return [(0, BAJA), (.34, pose(**ve)), (.56, pose(**ve)), (.90, pose(**reta)), (1.70, pose(**reta)), (1.74, pose(**SILLA)), (2.10, pose(**SILLA)), (2.62, pose(**RISTRE)), (3.32, pose(**RISTRE)), (3.44, pose(**clava)), (3.62, pose(**cede)), (3.90, pose(**vuelca)), (4.15, pose(**vuelca)), (4.55, pose(**SILLA)), (4.88, pose(**SILLA)), (4.92, BAJA), (5.3, BAJA)]
OIDO = V((.13, -.80, .84)); en_m_ = lambda x, y, z: V((x, y, z)) / TALLA
CEBA = dict(funda=1, apunta=1, pel=V((.03, -.25, -.15)), pyaw=2, ppit=12, yaw=4, pit=30, hyaw=-2, hpit=-6, pieI=en_m_(.04, -.40, 0), pieIy=6, talD=24, garraD=1, codoD=V((-.9, .1, -.5)),
            manoI=en_m_(.17, -.93, .80), codoI=V((.9, .1, -.2)), asta=V((-1, .05, .05)), dedosI=V((.05, -1, -.12)), garra=.12)
def canonazo():
    tira = dict(apunta=1, pomo=1, codoD=V((-.8, -.5, -.5)))
    # la izquierda no espera quieta: va a la cadera, sujeta la faja mientras entra la hoja, cede con ella y se marcha hacia el cañón
    faja = lambda x, y, z, **k: dict(manoI=en_m_(x, y, z), codoI=V((.8, .75, -.1)), asta=V((-.15, -.25, 1)), dedosI=V((-.35, -1, -.25)), garra=.45, **k)
    cruza = pose(**faja(.30, -.13, 1.00), apunta=1, saca=.36, pyaw=-8, yaw=4, hpit=4, manoD=en_m_(-.17, -.46, 1.16), codoD=V((-.8, .1, -.6)), lanza=V((-.08, -.45, -1)))
    entra = pose(**tira, **faja(.20, -.13, 1.095), saca=.36, manoD=en_m_(-.12, -.42, 1.30), pyaw=-8, yaw=8, hpit=5); dentro = dict(**tira, **faja(.195, -.085, 1.07), saca=0, manoD=en_m_(.02, -.32, 1.14), pyaw=-8, yaw=16, hpit=10, hyaw=0)
    suelta = pose(**{**dentro, 'pomo': 0, 'funda': 1, 'garraD': .3, 'yaw': 8, 'hpit': 7, 'manoI': en_m_(.27, -.12, 1.05), 'manoD': en_m_(-.02, -.42, 1.10), 'lanza': V((.8, -.4, .3))})
    mecha = pose(manoI=en_m_(.31, -.24, .99), codoI=V((.8, .6, -.2)), asta=V((-.5, -.5, .5)), dedosI=V((-.05, -1, -.5)), funda=1, apunta=.6, garraD=.8, pyaw=-6, yaw=0, hpit=8, manoD=en_m_(-.24, -.36, 1.04), codoD=V((-.8, .5, -.5)), lanza=V((.30, -.8, .45)))
    lleva = pose(**{**CEBA, 'pel': V((.01, -.08, -.05)), 'ppit': 4, 'pit': 10, 'hpit': 2, 'pieI': en_m_(.09, -.24, .06), 'talD': 6, 'manoD': en_m_(-.24, -.52, 1.16), 'codoD': V((-.8, .3, -.6)), 'lanza': V((.25, -.95, .15)), 'manoI': en_m_(.24, -.50, 1.02)})
    acerca = lambda z, y, **k: pose(**{**CEBA, 'manoD': OIDO / TALLA + en_m_(-.10, .19 + y, .10 + z), 'lanza': V((.42, -.81, -.42 + 2.4 * z)), **k})
    huye = dict(CEBA, pel=V((-.09, .07, -.08)), pyaw=-24, ppit=0, yaw=-14, pit=-2, hyaw=-10, hpit=12, pieI=BASE['pieI'], pieIy=BASE['pieIy'], talD=0, manoI=en_m_(.30, -.34, 1.26), codoI=V((.35, .6, -1)), asta=V((-.5, .2, .9)), dedosI=V((-.45, -.1, 1)), garra=.35, manoD=en_m_(-.46, -.20, 1.02), codoD=V((-.6, .7, -.5)), lanza=V((-.35, -.85, .35)))
    calma = pose(**{**huye, 'pel': V((-.04, .03, -.04)), 'pyaw': -10, 'yaw': -2, 'pit': 1, 'hyaw': 2, 'hpit': 0, 'manoI': en_m_(.31, -.16, 1.00), 'codoI': V((.7, .8, -.1)), 'asta': BASE['asta'], 'dedosI': BASE['dedosI'], 'manoD': en_m_(-.33, -.34, 1.02), 'garraD': .5})
    return [(0, BAJA), (.34, cruza), (.62, entra), (.96, pose(**dentro)), (1.02, pose(**dentro, funda=1)), (1.20, suelta), (1.42, mecha), (1.76, lleva), (2.08, acerca(.11, 0)), (2.22, acerca(.10, 0)), (2.42, acerca(0, 0)), (2.62, acerca(-.005, 0)),
        (2.78, pose(**{**huye, 'pel': V((-.01, -.14, -.12)), 'pieI': en_m_(.09, -.28, .025), 'talD': 10, 'manoI': en_m_(.22, -.62, 1.10), 'manoD': en_m_(-.22, -.52, 1.06), 'lanza': V((.1, -1, .1)), 'pyaw': -8, 'yaw': -4, 'pit': 14})),
        (3.02, pose(**huye)), (3.20, pose(**{**huye, 'pel': V((-.09, .08, -.085))})), (3.50, calma), (3.72, suelta), (3.90, pose(**dentro, funda=1)), (3.96, pose(**dentro)), (4.26, entra), (4.52, cruza), (4.95, BAJA)]
def cartel():
    puesta = lambda k, dx=0, dz=0: remacha(k, manoD=V((-.155 + dx, -.33 + .025 * k, 1.235 + dz + .006 * k)), canon=V((.05 + dx * .4, -1, .02 + dz * .5 + .03 * k)))
    mira = pose(sosten=.8, garraI=.4, pel=V((0, .02, -.05)), pyaw=-14, yaw=0, pit=-3, hyaw=0, hpit=-14, manoD=V((-.24, -.26, 1.17)), codoD=V((-.8, .6, -.2)), codoI=V((.7, .3, -.7)), canon=V((.10, -.90, -.20)), lomo=V((0, -.2, 1)))
    guarda = dict(pel=V((0, .0, -.03)), pyaw=-10, yaw=-10, pit=0, hyaw=-16, hpit=12, codoD=V((-.7, 1, .1)), lomo=V((0, -1, 0)), canon=V((0, 0, -1)), lanza=V((0, -1, .1)), dedosD=V((0, 0, -1)), manoD=V((-.245, .125, 1.215)), garraI=.5)
    cartel_ = lambda k=0: pose(colgado=1, suelta=1, pel=V((0, .015, -.012)), pyaw=6, yaw=10, pit=-4 - k, rol=-3, hyaw=-10, hpit=-5, garraD=1.4, manoD=V((-.40, -.235, 1.83 + .015 * k)), codoD=V((-1, -.25, -.45)), lanza=V((.9, .3, 0)), dedosD=V((.05, .10, 1)), garraI=.75, manoI=V((-.285, -.185, 1.555)), codoI=V((.55, -.6, -.75)), asta=V((.15, -.10, 1)), dedosI=V((-1, .15, .10)), pieI=V((.185, -.09, 0)), pieD=V((-.185, .07, 0)))
    return [(0, BAJA), (.45, mira), (.80, mira), (1.18, puesta(0, .0, .10)), *[k for i, (dx, dz) in enumerate(((0, .10), (.05, .05), (.0, .0), (.05, -.06))) for k in ((1.28 + .32 * i, puesta(0, dx, dz)), (1.33 + .32 * i, puesta(1, dx, dz)), (1.41 + .32 * i, puesta(0, dx, dz)))], (2.50, puesta(0, .05, -.04)),
        (2.95, pose(**{**guarda, 'manoD': V((-.31, .02, 1.30)), 'canon': V((0, -.35, -1)), 'lomo': V((0, -1, .3)), 'lanza': V((0, -1, .3))})), (3.18, pose(**guarda)), (3.26, pose(**guarda, colgado=1)), (3.36, pose(**guarda, colgado=1, suelta=1, garraD=.35)), (3.62, pose(**{**guarda, 'manoD': V((-.42, -.10, 1.30)), 'lanza': V((-.3, -.6, .8)), 'dedosD': V((0, -.8, -.5)), 'hyaw': -6, 'hpit': 2, 'manoI': V((.10, -.34, 1.36)), 'dedosI': V((-1, -.4, .1)), 'asta': V((.1, -.2, 1))}, colgado=1, suelta=1, garraD=.7)),
        (3.98, cartel_()), (4.10, cartel_(1)), (4.24, cartel_(1.6)), (4.42, cartel_(.4)), (5.10, cartel_(.7)), (5.42, pose(**{**guarda, 'manoD': V((-.42, -.02, 1.26)), 'dedosD': V((0, -.3, -.9)), 'hyaw': -4, 'hpit': 4}, colgado=1, suelta=1, garraD=.6)), (5.66, pose(**guarda, colgado=1, suelta=1, garraD=.4)), (5.74, pose(**guarda, colgado=1)), (5.80, pose(**guarda)), (5.96, pose(**{**guarda, 'manoD': V((-.33, .0, 1.27)), 'canon': V((0, -.4, -1)), 'lomo': V((0, -1, .3)), 'hpit': 6, 'hyaw': 0})), (6.4, BAJA)]
def dia_d():
    lee = lambda y, h, **k: pose(**{**dict(espalda=0, pel=V((0, .02, -.015)), pyaw=-4, yaw=y, pit=5, hyaw=h, hpit=22, garraD=.75, garraI=.75, manoD=V((-.235, -.43, 1.20)), codoD=V((-.7, .5, -.7)), lanza=V((.25, -.45, .85)), dedosD=V((.25, -.85, -.45)),
        manoI=V((.235, -.43, 1.20)), codoI=V((.7, .5, -.7)), asta=V((-.25, -.45, .85)), dedosI=V((-.25, -.85, -.45))), **k})
    junta = lee(0, 0, hpit=16, manoD=V((-.10, -.40, 1.20)), manoI=V((.10, -.40, 1.20)))
    baja_ = lee(0, 4, pit=0, hpit=2, manoD=V((-.30, -.24, 1.10)), manoI=V((.22, -.24, 1.02)), garraD=1)
    puño = dict(pel=V((0, .02, -.01)), pyaw=-10, yaw=-4, pit=-5, hyaw=0, hpit=-4, garraD=1.35, manoD=V((-.36, -.30, 1.52)), codoD=V((-.6, .3, -1)), lanza=V((.55, .20, .85)), dedosD=V((.1, -.05, 1)))
    manda = dict(pel=V((0, -.13, -.07)), pyaw=8, yaw=22, pit=5, hyaw=0, hpit=-2, garraD=.12, manoD=V((-.17, -.80, 1.40)), codoD=V((-.7, .2, -.8)), lanza=V((.55, .05, .85)), dedosD=V((.03, -1, .06)), pieI=V((.15, -.34, 0)), pieIy=6, talD=14)
    mira = pose(pel=V((0, .01, -.012)), pit=-4, hpit=-3, hyaw=10)
    return [(0, BAJA), (.40, lee(0, 0)), (.75, lee(3, 9)), (1.10, lee(-3, -9)), (1.45, lee(0, 0, hpit=24)), (1.75, junta), (1.95, baja_), (2.25, pose(**puño)), (2.42, pose(**{**puño, 'manoD': V((-.36, -.27, 1.60)), 'pit': -7})), (2.62, pose(**manda)), (3.30, pose(**{**manda, 'manoD': V((-.17, -.79, 1.38))})), (3.90, mira), (6.4, mira), (7.0, BAJA)]
def salto_de_isla():
    cadera = dict(garraD=1, manoD=V((-.205, -.13, 1.10)), codoD=V((-1, .55, -.05)), lanza=V((-.10, -.35, 1)), dedosD=V((1, -.45, -.30)))
    llama = pose(**cadera, pyaw=6, yaw=4, pit=-3, hpit=-6, garraI=.4, manoI=V((.40, -.38, 1.34)), codoI=V((.8, .4, -.5)), asta=V((-.4, .1, 1)), dedosI=V((.0, -.7, .8)))
    señala = lambda **k: pose(**{**dict(cadera, senala=1, pel=V((0, -.07, -.045)), pyaw=-12, yaw=-16, pit=2, hyaw=0, hpit=0, manoI=V((.13, -.84, 1.47)), codoI=V((.8, .1, -.6)), asta=V((-.2, 0, 1)), dedosI=V((-.02, -1, .03)), pieI=V((.17, -.30, 0)), pieIy=6, pieD=V((-.19, .14, 0)), pieDy=-40), **k})
    return [(0, BAJA), (.36, llama), (.66, señala()), (.80, señala(manoI=V((.13, -.86, 1.49)))), (2.48, señala()), (2.60, señala(pit=-2, pel=V((0, -.04, -.045)))), (3.35, señala()), (4.1, BAJA)]
def ofrenda():
    busca = dict(pyaw=-4, yaw=-6, pit=5, hyaw=8, hpit=14, manoI=V((.235, .02, 1.00)), codoI=V((.8, .75, -.1)), asta=V((.05, .75, .65)), dedosI=V((-.35, -.7, -.6)), garra=.8, abreI=26)
    saca = dict(pel=V((0, .01, -.02)), pyaw=-2, yaw=0, pit=2, hyaw=12, hpit=4, manoI=V((.36, -.38, 1.16)), codoI=V((.8, .5, -.4)), asta=V((.05, -.25, 1)), dedosI=V((.1, -1, -.1)), garra=1, abreI=30)
    alto = lambda **k: pose(**{**dict(pel=V((0, -.03, .0)), pyaw=2, yaw=4, pit=-4, hyaw=16, hpit=-9, manoI=V((.48, -.50, 1.72)), codoI=V((.7, .3, -.7)), asta=V((.16, -.10, 1)), dedosI=V((.45, -.9, .1)), garra=1, abreI=52, abreD=16, pieI=V((.12, -.24, 0)), talD=8), **k})
    return [(0, BAJA), (.34, pose(**busca)), (.52, pose(**busca)), (.84, pose(**saca)), (1.24, alto()), (1.44, alto(manoI=V((.48, -.51, 1.74)))), (1.58, alto(manoI=V((.46, -.60, 1.64)), asta=V((.10, -.55, .85)))), (1.72, alto(asta=V((.18, .02, 1)))), (1.88, alto(manoI=V((.47, -.58, 1.66)), asta=V((.10, -.45, .9)))), (2.06, alto()), (2.50, alto(manoI=V((.48, -.49, 1.72)))), (2.90, pose(**saca)), (3.14, pose(**busca)), (3.26, pose(**busca)), (3.6, BAJA)]
TIRADOR = dict(ENCARA, pyaw=-26, yaw=-14, hpit=8, hrol=-12, sep=.32, manoD=V((-.125, -.41, 1.55)), codoD=V((-1, .1, -.5)))
def cañones():
    """Los cañones de agosto: sin soltar el sable ni moverse del sitio, señala a los rivales y aguanta mientras disparan. Los tiempos son los de guillermo() en poderes.ts"""
    apunta = lambda **k: pose(**{**dict(senala=1, garraI=1, pel=V((0, -.005, -.012)), pyaw=-10, yaw=-8, pit=-4, hyaw=0, hpit=-4, manoI=V((.20, -.66, 1.60)), codoI=V((.9, .1, -.5)), asta=V((-.45, 0, .9)), dedosI=V((0, -1, .16))), **k})
    sube = pose(senala=.8, garraI=.9, pyaw=-4, yaw=8, pit=-2, hyaw=2, hpit=-2, manoI=V((.40, -.40, 1.16)), codoI=V((.9, .6, -.2)), asta=V((-.5, -.3, .7)), dedosI=V((.1, -1, -.35)))
    return [(0, BAJA), (.30, pose(pit=-5, hpit=-6, hyaw=0, manoI=V((.38, -.02, .86)))), (.62, sube), (.86, apunta(manoI=V((.20, -.68, 1.64)))), (1.02, apunta()), (3.3, apunta(pit=-5)), (3.9, sube), (4.5, BAJA)]
HABILIDADES = {
    'guillermo': ('guillermo', 4.5, cañones),
    'agustina': ('agustina', 4.95, canonazo),  # Cañonazo: se mete el sable en la faja, saca la mecha, se apoya en el tubo y lo ceba. Los tiempos son los de agustina() en poderes.ts
    # Tercer Ejército: manda avanzar con la fusta, llega con la izquierda en el brocal de la escotilla y, ya parado, señala y baja el brazo para que dispare. Los tiempos son los de patton() en poderes.ts
    'patton': ('patton', 8.7, lambda: [(0, BAJA), (.34, pose(pit=-6, hpit=-4, manoD=V((-.40, -.30, 1.66)), codoD=V((-.9, .2, -.4)), lanza=V((-.2, -.9, -.4)), dedosD=V((-.1, -.3, 1)))), (.62, pose(pit=3, manoD=V((-.24, -.74, 1.46)), codoD=V((-.8, .1, -.6)), lanza=V((.1, .1, 1)), dedosD=V((.05, -1, .15)))),
        (.90, pose(pit=3, manoD=V((-.24, -.74, 1.46)), codoD=V((-.8, .1, -.6)), lanza=V((.1, .1, 1)), dedosD=V((.05, -1, .15)))), *[(t, pose(**{**TORRE, **k})) for t, k in ((1.05, VIAJA), (2.95, VIAJA), (3.45, {}), (4.70, {}), (4.84, dict(manoI=V((.26, -.42, 1.80)), dedosI=V((.05, -.35, 1)), asta=V((-.5, .8, .3)), pit=-5)), (4.96, dict(manoI=V((.24, -.70, 1.30)), dedosI=V((0, -1, -.25)), pit=6)), (5.12, dict(pit=9, hpit=6, manoI=V((.26, -.62, 1.22)), dedosI=V((0, -1, -.35)))), (5.75, VIAJA), (8.7, VIAJA))]]),
    # ¡Podemos hacerlo!: remacha el panel que le baja la grúa, cuelga la remachadora del cinturón y alza el brazo como en el cartel. Los tiempos son los de rosie() en poderes.ts
    'rosie': ('rosie', 6.4, cartel),
    # Día D: estudia el mapa, lo dobla, alza el puño y da la orden; luego mira cómo desembarcan. Los tiempos son los de eisenhower() en poderes.ts, que pone el mapa entre sus manos
    'eisenhower': ('eisenhower', 7.0, dia_d),
    # Salto de isla en isla: señala el blanco, aguanta mientras caen las bombas y baja el brazo. Los tiempos son los de macarthur() en poderes.ts
    'macarthur': ('macarthur', 4.1, salto_de_isla),
    # salta y cae con la lanza por delante
    'aquiles': ('aquiles', 2., lambda: [(0, BAJA), (.32, pose(pel=V((0, .06, -.24)), pit=16, yaw=-14, manoD=V((-.48, .22, 1.10)), lanza=V((.05, -1, .25)), manoI=V((.26, -.40, 1.10)))),
        (.62, pose(alto=.52, pel=V((0, .06, 0)), pit=-14, yaw=-22, hpit=14, manoD=V((-.34, .16, 1.98)), codoD=V((-.8, .5, .1)), lanza=V((.12, -.90, -.42)), manoI=V((.40, -.44, 1.40)), pieI=V((.14, -.26, .22)), talI=26, pieD=V((-.15, .34, .16)), talD=60)),
        (.95, pose(**{**FONDO, 'pel': V((0, -.46, -.34)), 'pit': 26, 'manoD': V((-.06, -1.00, .98)), 'codoD': V((-1, .2, .3)), 'lanza': V((.05, -.86, -.50)), 'manoI': V((.52, -.26, 1.0)), 'escudo': V((.9, -.3, .2))})),
        (1.30, pose(**{**FONDO, 'pel': V((0, -.46, -.36)), 'pit': 28, 'manoD': V((-.06, -1.02, .94)), 'codoD': V((-1, .2, .3)), 'lanza': V((.05, -.84, -.54)), 'manoI': V((.52, -.26, .98)), 'escudo': V((.9, -.3, .2))})), (1.62, vuelve), (2., BAJA)]),
    # alza el estandarte
    'juana': ('juana', 2., lambda: [(0, BAJA), (.30, pose(pel=V((0, .03, -.08)), pit=6, hpit=10, manoI=V((.36, -.22, .98)), asta=V((.10, -.16, 1)))),
        (.75, pose(pel=V((0, -.04, 0)), pit=-8, hpit=-14, yaw=14, manoI=V((.26, -.40, 1.78)), codoI=V((.9, .3, -.3)), asta=V((.02, -.10, 1)), viento=16, manoD=V((-.56, -.10, 1.00)))),
        (1.45, pose(pel=V((0, -.04, 0)), pit=-8, hpit=-14, yaw=14, manoI=V((.26, -.40, 1.80)), codoI=V((.9, .3, -.3)), asta=V((-.04, -.08, 1)), viento=-10, manoD=V((-.56, -.10, 1.00)))), (2., BAJA)]),
    # rodilla en tierra y la espada al cielo
    'juana1': ('juana', 2.3, lambda: [(0, BAJA), *sube, *[(t, pose(pel=V((0, 0, -.44)), pit=-4, hyaw=0, hpit=h, yaw=4, pieI=V((.15, -.34, 0)), pieD=V((-.15, .42, .02)), talD=66, manoD=V((-.20, -.46, z)), codoD=V((-.9, .2, -.4)), lanza=V((0, -.40, 1)), manoI=V((.48, .02, 1.12)), codoI=V((.8, .3, -.6)), asta=V((.10, .35, 1)), viento=v))
        for t, h, z, v in ((.55, 14, 1.10, 0), (.95, -26, 1.62, 10), (1.50, -28, 1.66, -10))],
        # la baja por delante, en arco: si va derecha al reposo la muñeca se da la vuelta
        (1.82, pose(pel=V((0, 0, -.24)), pit=0, hpit=-6, yaw=4, pieI=V((.145, -.25, 0)), pieD=V((-.15, .30, .02)), talD=40, manoD=V((-.32, -.46, 1.14)), codoD=V((-.8, .4, -.4)), lanza=V((0, -.95, .40)), manoI=V((.42, -.14, 1.14)), asta=V((.08, .20, 1)))),
        (2.06, pose(pel=V((0, .01, -.08)), manoD=V((-.36, -.14, .92)), lanza=V((.12, -.96, -.15)))), (2.3, BAJA)]),
    # alza el cetro, da un paso y señala con él al rival mientras el áspid repta hasta él
    'cleopatra': ('cleopatra', 2.6, lambda: [(0, BAJA), (.40, pose(pel=V((0, .06, -.05)), pyaw=8, yaw=14, pit=-7, hyaw=0, hpit=-6, manoI=V((.32, -.16, 1.52)), codoI=V((.7, .1, -.7)), asta=V((.06, .20, 1)), manoD=V((-.32, .02, .79)))),
        (.54, pose(pel=V((0, .07, -.06)), pyaw=10, yaw=16, pit=-8, hyaw=0, hpit=-6, manoI=V((.32, -.14, 1.54)), codoI=V((.7, .1, -.7)), asta=V((.06, .26, 1)), manoD=V((-.32, .03, .80)))),
        *[(t, pose(pel=V((0, -.22 - d, -.11)), pyaw=-22, yaw=-20, pit=9, hyaw=0, hpit=4, pieI=V((.12, -.42, 0)), talD=22, manoI=V((.16, -1.0 - d, 1.12 - d)), codoI=V((.5, .1, -.9)), asta=V((.04, -.72, .70)), manoD=V((-.38, .10, .74)))) for t, d in ((.80, 0), (1.95, .03))],
        (2.25, pose(pel=V((0, -.06, -.06)), pyaw=-10, yaw=-4, pit=3, pieI=V((.11, -.26, .03)), talI=-8, talD=8, manoI=V((.32, -.44, 1.16)), codoI=V((.6, .1, -.8)), asta=V((.03, -.30, 1)), manoD=V((-.32, -.02, .75)))), (2.6, BAJA)]),
    # recoge los brazos sobre el pecho y los abre como alas
    'isis': ('isis', 2.6, lambda: [(0, BAJA), (.42, pose(pel=V((0, .02, -.08)), pyaw=-4, pit=8, hpit=12, hyaw=0, manoD=V((-.30, -.42, 1.12)), lanza=V((.10, -.06, 1)), manoI=V((.10, -.38, 1.26)), codoI=V((.8, .4, -.5)))),
        *[(t, pose(pel=V((0, -.04, -.01)), pyaw=0, yaw=0, pit=-7, hpit=-10, hyaw=0, manoD=V((-.70, -.22, z)), codoD=V((-.4, .6, -.7)), lanza=V((-.14, -.04, 1)), manoI=V((.74, -.20, z + .06)), codoI=V((.4, .6, -.7)), garra=.15)) for t, z in ((.95, 1.44), (1.40, 1.48), (1.80, 1.46))],
        (2.2, pose(pel=V((0, .01, -.03)), manoD=V((-.54, -.28, 1.20)), manoI=V((.50, -.32, 1.24)), codoI=V((.5, .7, -.5)))), (2.6, BAJA)]),
    # Muérdago: mete la mano bajo el manto, saca el ramo de la cintura y lo alza ante los suyos, sin quitarle ojo; lo sacude y lo guarda. Los tiempos son los de druida() en poderes.ts, que pone el ramo en su mano
    'druida': ('druida', 3.6, ofrenda),
    # sin dejar de mirar al frente, alza el cuenco al cielo con las dos manos y lo sostiene mientras cae la luz
    'dama': ('dama', 2.7, lambda: [(0, BAJA), (.34, pose(pel=V((0, .02, -.08)), pyaw=0, yaw=0, pit=9, hpit=14, hyaw=0, cuenco=V((0, .01, -.03)))), *[(t, pose(pel=V((0, .02, .01)), pyaw=0, yaw=0, pit=-8, hyaw=0, hpit=-14, pieI=V((.11, -.18, 0)), cuenco=V((0, -.05, z)), codoD=V((-.9, .1, -.5)), codoI=V((.9, .1, -.5)), abreI=22, abreD=22)) for t, z in ((.86, .56), (1.30, .59), (1.80, .58))],
        (2.25, pose(pel=V((0, .02, -.03)), pyaw=-4, yaw=0, hyaw=0, hpit=4, cuenco=V((0, -.03, .12)), abreI=6, abreD=6)), (2.7, BAJA)]),
    # alza el cetro al cielo sin dejar de mirar al frente y lo sostiene mientras baja la luz
    'isabel': ('isabel', 2.6, lambda: [(0, BAJA), (.36, pose(pel=V((0, .03, -.05)), pyaw=0, yaw=0, pit=5, hyaw=0, hpit=6, manoD=V((-.24, -.38, 1.12)), manoI=V((.14, -.34, 1.18)), codoI=V((.8, .3, -.6)), garra=.2, abreD=14, abreI=8)),
        *[(t, pose(pel=V((0, .01, .005)), pyaw=0, yaw=0, pit=-7, hyaw=0, hpit=-13, manoD=V((-.32, -.26, z)), codoD=V((-1, .1, -.3)), lanza=V((.02, -.06, 1)), manoI=V((.46, -.34, 1.26)), codoI=V((.7, .6, -.5)), garra=.1, abreD=38, abreI=26, pieI=V((.11, -.18, 0)))) for t, z in ((.84, 1.96), (1.30, 1.98), (1.75, 1.97))],
        (2.15, pose(pel=V((0, .01, -.03)), manoD=V((-.36, -.36, 1.46)), codoD=V((-.8, .4, -.5)), manoI=V((.38, -.22, 1.08)), abreD=20, abreI=12)), (2.6, BAJA)]),
    # alza el cetro, lo adelanta derecho hacia los rivales y lo sostiene
    'isabel1': ('isabel', 1.9, lambda: [(0, BAJA), (.36, alza), (.46, alza), *[(t, pose(pel=V((0, -.10, -.03)), pyaw=8, yaw=10, pit=-3, hyaw=0, hpit=-10, manoD=V((-.34, y, z)), codoD=V((-.8, .2, -.6)), lanza=V((-.16, -.55, .82)), manoI=V((.15, -.32, 1.26)), codoI=V((.8, .3, -.6)), garra=.15, abreD=34, abreI=10, pieI=V((.11, -.26, 0)), talD=10)) for t, y, z in ((.64, -.72, 1.62), (1.30, -.73, 1.60))], (1.9, BAJA)]),
    # se lleva la mano al corazón y alza el anj ante los suyos
    'isis1': ('isis', 2.3, lambda: [(0, BAJA), (.36, pose(pel=V((0, .03, -.06)), pit=6, hpit=10, hyaw=0, manoD=V((-.36, -.34, 1.10)), manoI=V((.10, -.24, 1.32)), codoI=V((.9, .2, -.4)))),
        *[(t, pose(pel=V((0, -.08, 0)), pyaw=-12, yaw=6, pit=-5, hpit=-12, hyaw=0, pieI=V((.12, -.26, 0)), talD=10, manoD=V((-.26, -.42, z)), codoD=V((-.8, .2, -.5)), lanza=V((.02, -.12, 1)), manoI=V((.10, -.24, 1.36)), codoI=V((.9, .2, -.4)))) for t, z in ((.80, 1.66), (1.50, 1.70))],
        (1.90, pose(pel=V((0, 0, -.03)), manoD=V((-.36, -.38, 1.30)), codoD=V((-.6, .6, -.5)), manoI=V((.24, -.32, 1.20)))), (2.3, BAJA)]),
    # lanza el martillo, espera con la mano abierta y lo recoge
    'thor': ('thor', 2.2, lambda: [(0, BAJA), (.40, pose(pel=V((0, .10, -.09)), pyaw=-34, yaw=-22, pit=-8, hyaw=2, manoD=V((-.52, .36, 1.62)), codoD=V((-.8, .5, .1)), lanza=V((-.05, .75, .65)), manoI=V((.26, -.58, 1.38)), pieI=V((.14, -.26, .06)), talI=-14)),
        (.66, pose(**{**FONDO, 'manoD': V((-.06, -.98, 1.42)), 'codoD': V((-1, .1, -.1)), 'lanza': V((.05, -.95, .30)), 'manoI': V((.50, .06, 1.12))})), (1.0, pose(**{**FONDO, 'pel': V((0, -.30, -.16)), 'pit': 8, 'manoD': V((-.12, -.88, 1.50)), 'codoD': V((-1, .1, -.1)), 'lanza': V((.05, -.60, .80)), 'manoI': V((.48, .02, 1.12))})),
        (1.36, pose(pel=V((0, -.16, -.10)), pieI=V((.14, -.46, 0)), talD=16, yaw=12, manoD=V((-.18, -.74, 1.52)), codoD=V((-1, .1, -.1)), lanza=V((.05, -.40, .90)))), (1.54, pose(pel=V((0, .02, -.08)), pieI=V((.14, -.40, .02)), yaw=-16, manoD=V((-.40, -.18, 1.56)), lanza=V((-.05, .20, 1)))), (2.2, BAJA)]),
    # llama a la tormenta y golpea el suelo
    'thor1': ('thor', 2.6, lambda: [(0, BAJA), (.45, pose(pel=V((0, .02, -.02)), pit=-12, hpit=-24, hyaw=0, yaw=6, manoD=V((-.20, -.10, 2.10)), codoD=V((-1, .1, 0)), lanza=V((0, -.05, 1)), manoI=V((.56, -.10, 1.10)))),
        (1.02, pose(pel=V((0, .02, 0)), pit=-14, hpit=-28, hyaw=0, yaw=6, manoD=V((-.20, -.10, 2.14)), codoD=V((-1, .1, 0)), lanza=V((0, .05, 1)), manoI=V((.60, -.10, 1.16)))),
        (1.20, pose(alto=.34, pel=V((0, -.05, 0)), pit=-10, hpit=6, manoD=V((-.22, .05, 2.02)), codoD=V((-.9, .2, .1)), lanza=V((0, .7, .7)), manoI=V((.40, -.30, 1.6)), pieI=V((.15, -.20, .16)), talI=24, pieD=V((-.15, .20, .14)), talD=44)),
        *[(t, pose(pel=V((0, -.16, z)), pit=40, ppit=10, hpit=2, yaw=12, manoD=V((-.02, -.80, .52)), codoD=V((-1, .1, .2)), lanza=V((.05, -.72, -.68)), manoI=V((.46, .06, .90)), pieI=V((.16, -.46, 0)), pieD=V((-.16, .30, .02)), talD=60)) for t, z in ((1.40, -.44), (1.80, -.46))], (2.6, BAJA)]),
    # reúne la magia arriba y clava el báculo
    'merlin': ('merlin', 2.6, lambda: [(0, BAJA), (.40, pose(pel=V((0, .02, -.07)), pit=10, hpit=14, manoD=V((-.34, -.42, 1.02)), lanza=V((.15, -.20, 1)), manoI=V((.26, -.52, 1.04)))),
        *[(t, pose(pel=V((0, 0, 0)), pit=-10, hpit=-18, hyaw=0, manoD=V((-.42, -.20, 1.66)), codoD=V((-.9, .2, -.3)), lanza=V((x, -.05, 1)), manoI=V((.54, -.22, 1.78)), codoI=V((.9, .3, -.4)))) for t, x in ((.80, -.10), (1.08, .04))],
        *[(t, pose(pel=V((0, -.04, -.10)), pit=8, hpit=4, manoD=V((-.36, -.50, 1.12)), lanza=V((.02, -.02, 1)), manoI=V((.54, -.36, y)))) for t, y in ((1.24, 1.26), (1.75, 1.30))], (2.6, BAJA)]),
    # presenta la katana y se planta delante de los suyos
    'samurai': ('samurai', 2.2, lambda: [(0, BAJA), *[(t, pose(pel=V((0, .02, -.02)), pit=-4, hpit=h, yaw=2, hyaw=0, manoD=V((-.10, -.44, z)), codoD=V((-.9, .3, -.2)), codoI=V((.9, .3, -.2)), lanza=V((.02, -.08, 1)))) for t, h, z in ((.40, 10, 1.34), (.72, -6, 1.44))],
        *[(t, pose(pel=V((0, -.06, z)), pit=8, hpit=0, yaw=-6, hyaw=4, pieI=V((.26, -.34, 0)), pieIy=22, pieD=V((-.28, .22, 0)), manoD=V((-.30, -.26, 1.34)), codoD=V((-.9, .4, -.1)), codoI=V((.9, .3, -.5)), lanza=V((.30, -.80, .50)))) for t, z in ((.95, -.24), (1.65, -.26))], (2.2, BAJA)]),
    # se agacha, abre los brazos y ruge
    'jaguar': ('jaguar', 2.2, lambda: [(0, BAJA), (.36, pose(pel=V((0, .02, -.26)), pit=30, hpit=30, manoD=V((-.30, -.40, .92)), lanza=V((.30, -.80, -.10)), manoI=V((.26, -.46, 1.0)), escudo=V((.2, -.95, .1)), pieI=V((.20, -.26, 0)), pieD=V((-.22, .18, 0)))),
        *[(t, pose(pel=V((0, -.08, -.10)), pit=-14 + d, hyaw=6 * d, hpit=-20 + d, yaw=0, manoD=V((-.74, -.10, 1.50)), codoD=V((-.6, .7, -.5)), lanza=V((-.35, -.15, 1)), manoI=V((.70, -.12, 1.46)), codoI=V((.6, .7, -.5)), escudo=V((.7, -.7, .2)), pieI=V((.22, -.34, 0)), pieD=V((-.24, .20, 0)))) for t, d in ((.68, 0), (.80, 2), (.92, -2), (1.04, 2), (1.16, -2), (1.35, 0))], (2.2, BAJA)]),
    # baja la cara con los brazos recogidos y de golpe los abre y clava la mirada, echada hacia el rival
    # el arco se deshace en luz, se lleva los dedos a los labios con la palma hacia sí y abre el brazo desde el codo, bajo y sin estirarlo del todo: la mano va la última y queda ofrecida, y los dedos le llaman. Los momentos los usa poderes.ts
    'ishtar': ('ishtar', 3.5, lambda: (lambda m: [
        (0, {**BAJA, 'dedosI': V((.1, -.6, -.8))}), (.28, m((.39, -.24, 1.06), (.12, -.44, .88), (.05, -.7, -.6), .8, carga=.5, codoI=BASE['codoI'])),
        (.44, m((.35, -.32, 1.17), (.40, -.40, .80), (-.2, -.85, -.1), .5, pyaw=-31)),
        (.80, m((.15, -.34, 1.40), (.70, -.25, .60), (-.55, -.25, .70), .32, pel=V((-.05, .03, -.02)), pyaw=-34, hpit=1)),
        (1.12, m((-.005, -.215, 1.61), (.75, -.25, .50), (-.45, .28, .85), .20, pel=V((-.05, .045, -.026)), pyaw=-37, yaw=14, hyaw=2, hpit=4, hrol=6, abre=.06)),
        (1.40, m((-.01, -.205, 1.617), (.75, -.25, .50), (-.45, .32, .85), .18, pel=V((-.05, .055, -.030)), pyaw=-38, yaw=14, hyaw=2, hpit=3, hrol=7, abre=.08)),
        (1.62, m((.04, -.42, 1.56), (.92, -.10, .25), (-.15, -.30, .95), .12, pel=V((-.03, .0, -.030)), pyaw=-41, yaw=4, hyaw=2, hpit=-3, hrol=6, abre=.22, manoD=V((-.36, .06, .87)))),
        (1.84, m((.095, -.68, 1.46), (.96, -.04, .18), (0, -.95, .35), .06, **(da := dict(pel=V((-.015, -.045, -.034)), prol=5, pyaw=-44, yaw=-4, pit=-4, hyaw=2, hpit=-9, hrol=6, abre=.38, manoD=V((-.38, .10, .89)), pieI=V((.08, -.24, 0)), talI=2)))),
        (2.06, m((.105, -.71, 1.43), (.96, -.04, .18), (0, -1, -.02), .10, **{**da, 'abre': .42, 'yaw': -5})), (2.46, m((.115, -.65, 1.42), (.96, -.04, .20), (0, -.90, .40), .55, **{**da, 'hpit': -8, 'hrol': 8, 'yaw': -2})),
        (2.82, m((.27, -.45, 1.17), (.55, -.35, .70), (.05, -.90, -.25), .45, pyaw=-36, yaw=10, abre=.18)), (3.08, m((.37, -.25, 1.03), (.14, -.42, .90), (.1, -.65, -.65), .85, carga=.6, abre=.06, codoI=BASE['codoI'])), (3.5, {**BAJA, 'dedosI': V((.1, -.6, -.8))})])(
        lambda mano, asta, dedos, garra, **k: pose(**{**dict(carga=0, codoI=V((.55, .25, -1)), manoI=V(mano), asta=V(asta), dedosI=V(dedos), garraI=garra), **k}))),
    'medusa': ('medusa', 2.4, lambda: [(0, BAJA), (.48, pose(pel=V((0, .08, -.07)), pyaw=0, yaw=0, pit=10, hyaw=0, hpit=30, garra=.8, manoD=V((-.16, -.48, 1.16)), codoD=V((-.9, .3, -.5)), manoI=V((.18, -.50, 1.10)), codoI=V((.9, .3, -.5)))),
        *[(t, pose(pel=V((0, -.20, -.09)), pyaw=0, yaw=0, pit=13 + d, hyaw=0, hpit=-4 + d, garra=.15, pieI=V((.14, -.42, 0)), talD=18, manoD=V((-.62, -.10, 1.16 + .01 * d)), codoD=V((-.6, .8, -.2)), manoI=V((.62, -.12, 1.18 + .01 * d)), codoI=V((.6, .8, -.2)))) for t, d in ((.82, 0), (1.2, 2), (1.6, 0))], (2.4, BAJA)]),
    'gengis': ('gengis', 2.2, lambda: [(0, BAJA), *[(t, pose(**{**E_['alza'], 'pit': -16, 'hpit': -26, 'manoI': V((.06, -.58, 1.86)), 'asta': V((.10, .55, .84)), 'manoD': V((-.12, .14 * k - .06, 1.52 - .06 * k)), 'garra': 1})) for t, k in ((.45, 0), (.78, 1))],
        (.88, pose(**{**E_['golpe'], 'pit': -16, 'hpit': -26, 'manoI': V((.06, -.60, 1.88)), 'asta': V((.10, .50, .86)), 'manoD': V((-.26, .26, 1.42))})), (1.45, pose(**{**E_['golpe'], 'pit': -14, 'hpit': -24, 'manoI': V((.06, -.60, 1.84)), 'asta': V((.10, .45, .88)), 'manoD': V((-.28, .24, 1.38))})), (2.2, BAJA)]),
    # saca la flecha, echa el cuerpo atrás y la suelta al cielo
    'arquero': ('arquero', 2.7, lambda: [*SAQUE, (.82, pose(**MONTA)), *[(t, pose(**{**TENSA, 'pit': -14, 'hpit': -26, 'manoI': V((.05, -.60, 1.82)), 'asta': V((.08, .50, .86)), 'manoD': V((-.18, .14, 1.40))})) for t in (1.12, 1.25)],
        *[(t, pose(**{**SUELTA, 'pit': -14, 'hpit': -26, 'manoI': V((.05, -.60, 1.82)), 'asta': V((.08, .50, .86)), 'manoD': V((-.28, .26, 1.32))})) for t in (1.32, 1.75)], (2.45, pose(sale=0)), (2.7, BAJA)]),
    # alza el arco y se desvanece; en el carro va en vilo con la espada y da el tajo al pasar por el rival. Reaparece en su sitio, otra vez con el arco. poderes.ts lleva el carro con estos mismos tiempos
    'quijote': ('quijote', 5.3, gigantes),
    'ramses': ('ramses', 4.4, lambda: [(0, BAJA), (.20, pose(pel=V((0, .02, -.06)), pit=5, hpit=4, manoI=V((.42, -.36, 1.02)))), (.55, pose(**ALZA)), (1.08, pose(**ALZA)), (1.12, pose(**MONTADO)), (1.60, pose(**{**MONTADO, 'pit': 20, 'yaw': 4, 'manoD': V((-.36, -.44, 1.80)), 'lanza': V((.05, -.85, .50))})), (2.05, pose(**MONTADO)), (2.35, pose(**MONTADO)),
        (2.67, pose(**ARMA)), (2.90, pose(**TAJO)), (3.13, pose(**{**TAJO, 'manoD': V((-.50, .02, .98)), 'lanza': V((-.55, .75, -.35))})), (3.60, pose(**MONTADO)), (3.98, pose(**MONTADO)), (4.02, BAJA), (4.4, BAJA)], traquetea),
    # planta el cetro, le arranca el corazón al rival, alza la balanza y cierra el puño al dictar sentencia
    'anubis': ('anubis', 2.8, lambda: [(0, BAJA), (.40, pose(pel=V((0, .03, -.05)), pyaw=-16, yaw=-6, pit=3, hyaw=2, hpit=4, manoI=V((.30, -.30, 1.16)), codoI=V((.8, .5, -.4)))),
        (.72, pose(pel=V((0, -.10, -.06)), pyaw=-20, yaw=-14, pit=5, hyaw=0, hpit=2, pieI=V((.14, -.34, 0)), talD=10, manoI=V((.18, -.82, 1.40)), codoI=V((.7, .3, -.7)), garra=.3)),
        *[(t, pose(pel=V((0, -.06, -.01)), pyaw=-16, yaw=-8, pit=-3, hyaw=0, hpit=-4, pieI=V((.14, -.34, 0)), talD=8, manoI=V((.24, -.62, z)), codoI=V((.9, .2, -.5)))) for t, z in ((1.08, 1.76), (1.45, 1.78), (1.80, 1.77))],
        (1.98, pose(pel=V((0, -.12, -.08)), pyaw=-18, yaw=-12, pit=8, hyaw=0, hpit=8, pieI=V((.14, -.36, 0)), talD=12, manoI=V((.22, -.56, 1.34)), codoI=V((.8, .4, -.5)))),
        (2.30, pose(pel=V((0, -.08, -.06)), pyaw=-15, yaw=-8, pit=5, hpit=4, pieI=V((.14, -.30, 0)), talD=8, manoI=V((.24, -.46, 1.24)), codoI=V((.8, .5, -.4)))), (2.8, BAJA)]),
    # llama al águila con la mano izquierda en alto, la sigue con la mirada y le señala la presa. El rayo no se mueve de su sitio
    'zeus': ('zeus', 3.3, lambda: [(0, BAJA), (.22, pose(pel=V((0, .02, -.08)), pit=8, hpit=6, manoI=V((.40, -.34, 1.16)), codoI=V((.7, .6, -.4)))),
        *[(t, pose(pel=V((0, .05, 0)), pyaw=-10, yaw=-6, pit=-9, hyaw=10, hpit=-24, manoI=V((.36, -.16, z)), codoI=V((.9, .1, -.4)), garra=.1)) for t, z in ((.60, 2.0), (1.2, 2.03))],
        *[(t, pose(pel=V((0, -.14, -.08)), pyaw=-20, yaw=-8, pit=6, hyaw=8, hpit=h, manoI=V((.16, -.80, 1.52)), codoI=V((.8, .4, -.5)), garra=.25, pieI=V((.14, -.42, 0)), talD=14)) for t, h in ((1.70, -8), (2.60, 0))], (3.3, BAJA)]),
    # voltea la lanza en el puño, la arroja como una jabalina y la recoge del aire cuando vuelve hecha luz
    'atenea1': ('atenea', 2.4, lambda: [(0, BAJA), (.20, pose(pel=V((0, .03, -.05)), pyaw=-20, manoD=V((-.48, -.24, 1.34)), codoD=V((-.8, .5, -.3)), lanza=V((.02, .10, 1)))),
        *[(t, pose(pel=V((0, .10 + d, -.08)), pyaw=-32, yaw=-22, pit=-8, hyaw=2, vuelta=180, manoD=V((-.56, .18 + d, 1.80)), codoD=V((-1, .25, .1)), lanza=V((-.08, 1, .04)), manoI=V((.18, -.58, 1.40)), codoI=V((.9, .2, -.5)), escudo=V((.35, -.93, .1)), pieI=V((.14, -.28, .05)), talI=-14)) for t, d in ((.50, 0), (.62, .03))],
        *[(t, pose(pel=V((0, -.26, -.12)), pyaw=8, ppit=6, yaw=24, pit=12, hyaw=0, hpit=2, vuelta=180, manoD=V((-.12, -.84, z)), codoD=V((-.8, .2, -.6)), lanza=V((.05, -.30, .95)), manoI=V((.50, -.10, 1.08)), codoI=V((.3, .9, -.1)), escudo=V((.88, -.45, .1)), pieI=V((.14, -.52, 0)), talD=28)) for t, z in ((.84, 1.40), (1.02, 1.28))],
        (1.32, pose(pel=V((0, -.12, -.06)), pyaw=-6, yaw=8, pit=2, hyaw=0, hpit=-4, manoD=V((-.30, -.52, 1.50)), codoD=V((-.8, .4, -.5)), lanza=V((0, -.10, 1)), pieI=V((.125, -.34, .03)), talD=10)),
        (1.75, pose(pel=V((0, -.10, -.05)), pyaw=-8, yaw=8, hyaw=0, hpit=-4, manoD=V((-.32, -.48, 1.46)), codoD=V((-.8, .4, -.5)), lanza=V((0, -.06, 1)), pieI=V((.125, -.32, 0)), talD=8)), (2.4, BAJA)]),
    # desenvaina, se encoge con la espada baja y embiste a fondo como el espolón de su trirreme, con el otro brazo echado atrás
    # Andanada: guarda la pistola en la faja, desenvaina con la izquierda mientras el brazo derecho cuelga, apunta y los cañones tiran desde detrás del equipo; luego todo vuelve a su sitio. Los tiempos son los de lezo() en poderes.ts
    'lezo': ('lezo', 6.7, andanada),
    'artemisia': ('artemisia', 3., lambda: [(0, BAJA), *saca, (.48, g(pel=V((0, .05, -.05)), pyaw=-20, yaw=-10, pit=-4, hpit=-3, manoD=V((-.34, -.22, 1.80)), codoD=V((-.95, .2, .1)), lanza=V((.05, -.10, 1)), manoI=V((.40, -.10, 1.02)))),
        *[(t, g(pel=V((0, y, z)), pyaw=-26, yaw=-14, pit=pit, hyaw=2, hpit=-2, apunta=1, manoD=V((-.20, y - .74, 1.42)), codoD=V((-1, .3, -.2)), lanza=V((.03, -1, .02)), manoI=V((.42, .06, 1.00)), codoI=V((.6, .8, -.1)), pieI=V((.14, -.42, 0)), talD=14)) for t, y, z, pit in ((.76, -.14, -.09, 5), (.90, -.12, -.08, 3), (1.80, -.13, -.08, 4), (1.95, -.17, -.10, 7), (2.20, -.12, -.08, 3))],
        *mete(2.45)]),
    # planta la lanza, da un paso y alza el escudo delante de los suyos
    'atenea': ('atenea', 2.4, lambda: [(0, BAJA), (.38, pose(pel=V((0, .04, -.12)), pyaw=-22, yaw=-10, pit=10, hpit=8, manoI=V((.30, -.26, 1.00)), codoI=V((.7, .7, -.2)), escudo=V((.70, -.70, .1)))),
        *[(t, pose(pel=V((0, -.12, -.06)), pyaw=-6, yaw=4, pit=-4, hyaw=0, hpit=-6, manoI=V((.04, -.52, z)), codoI=V((1, -.1, -.1)), escudo=V((.06, -1, .16)), pieI=V((.13, -.40, 0)), talD=14)) for t, z in ((.80, 1.46), (1.20, 1.50), (1.70, 1.47))], (2.4, BAJA)]),
    # se planta tras el escudo, cierra el muro de un pisotón y golpea la lanza contra el borde para que vayan a por él
    'leonidas': ('leonidas', 2.6, lambda: [(0, BAJA), (.30, pose(pel=V((0, .04, -.07)), pyaw=-20, yaw=-10, pit=4, hpit=6, manoI=V((.24, -.34, 1.26)), pieI=V((.16, -.22, .16)), talI=-10)),
        *[(t, pose(pel=V((0, -.10, z)), pyaw=-8, yaw=4, pit=10, hyaw=2, hpit=2, manoD=V((-.42, -.26, 1.10)), codoD=V((-.7, .7, -.3)), lanza=V((.04, -.10, 1)), manoI=V((.10, -.58, 1.12)), codoI=V((.9, .4, -.4)), escudo=V((.08, -1, .04)), pieI=V((.17, -.38, 0)), pieD=V((-.19, .16, 0)), talD=8)) for t, z in ((.52, -.20), (.66, -.18), (.95, -.17))],
        *[(t, pose(pel=V((0, -.10, -.17)), pyaw=-8, yaw=y_, pit=8, hyaw=-y_ / 2, hpit=-8, boca=.8, manoD=V((x, -.56, z)), codoD=V((-.9, .4, -.3)), lanza=V((q, -.14, 1)), manoI=V((.12, -.58, 1.14)), codoI=V((.9, .4, -.4)), escudo=V((.10, -1, .06)), pieI=V((.17, -.38, 0)), pieD=V((-.19, .16, 0)), talD=8))
          for t, y_, x, z, q in ((1.14, -8, -.50, 1.18, -.16), (1.26, 6, -.26, 1.14, .12), (1.46, -8, -.50, 1.18, -.16), (1.58, 6, -.26, 1.14, .12), (1.80, 2, -.34, 1.14, .02))], (2.6, BAJA)]),
    # firmes; a la vez que sus compañeros, da un paso, baja la pica en oblicuo con el cuento en el suelo y aguanta la guardia, agachado tras ella
    'tercio': ('tercio', 3.0, lambda: [(0, BAJA), (.30, BAJA), (.56, pose(pel=V((0, .02, -.08)), pyaw=-20, yaw=-8, hpit=3, junta=1, sep=.36, resbala=.1, manoD=V((-.38, -.12, 1.10)), codoD=V((-.4, 1, -.3)), codoI=V((.9, .2, -.4)), lanza=V((.03, -.34, .94)), pieI=V((.15, -.34, .14)), talI=-8)),
        *[(t, pose(pel=V((0, -.08, z)), pyaw=-30, ppit=8, yaw=-10, pit=16, hyaw=8, hpit=h - 4, junta=1, sep=.46, resbala=.38, manoD=V((-.27, .04, .69)), codoD=V((-.5, 1, .1)), codoI=V((.9, .1, -.4)), lanza=V((.06, -.68, .73)), pieI=V((.15, -.52, 0)), pieIy=4, pieD=V((-.17, .34, 0)), pieDy=-50, talD=16)) for t, z, h in ((.80, -.34, 4), (.92, -.31, 0), (1.5, -.32, -2), (2.2, -.31, -2))],
        (2.6, vuelve), (3.0, BAJA)]),
    # Ceriñola: alza la bengala mientras llegan los arcabuceros y apuntan, y la baja al frente gritando fuego. Los tiempos son los de poderes.ts
    'capitan': ('capitan', 3.3, lambda: [(0, BAJA), (.55, pose(resbala_b=.24, apunta=.3, pel=V((0, .04, -.01)), pyaw=-16, yaw=-10, pit=-6, hyaw=0, hpit=-5, manoD=V((-.36, -.14, 1.92)), codoD=V((-1, .1, -.2)), lanza=V((-.04, .02, 1)))), (1.62, pose(resbala_b=.30, apunta=.3, pel=V((0, .05, -.01)), pyaw=-18, yaw=-12, pit=-7, hyaw=0, hpit=-5, manoD=V((-.36, -.10, 1.95)), codoD=V((-1, .1, -.2)), lanza=V((-.04, .12, 1)))),
        *[(t, pose(**{**ORDENA, 'manoD': V((-.16, y_, z))})) for t, y_, z in ((1.92, -.80, 1.50), (2.08, -.78, 1.53), (2.60, -.78, 1.52))], (3.3, BAJA)]),
    # Las cuentas: se lleva la bengala al pecho, los repasa y la tiende a los suyos, de un lado a otro
    'capitan1': ('capitan', 2.4, lambda: [(0, BAJA), (.36, pose(pel=V((0, .02, -.05)), pit=6, hpit=10, yaw=12, manoD=V((-.04, -.36, 1.30)), lanza=V((.25, -.10, 1)))), *[(t, pose(**{**ORDENA, 'yaw': y_, 'hyaw': y_, 'pel': V((0, -.05, -.05)), 'pieI': V((.15, -.26, 0)), 'manoD': V((x, -.70, 1.46)), 'lanza': V((d, -1, .45))})) for t, y_, x, d in ((.80, -14, -.44, -.45), (1.35, 26, .02, .40), (1.6, 28, .04, .42))], (2.4, BAJA)]),
    # Orden oblicuo: con el bastón plantado señala al rival mientras forman, alza el brazo y lo baja al frente para dar fuego. Los tiempos son los de poderes.ts
    # Montgisard: hinca la rodilla ante la cruz de su espada, como ante la Vera Cruz la víspera de la batalla, y se levanta con ella en alto. Los tiempos son los de poderes.ts
    'balduino': ('balduino', 4.0, lambda: [(0, BAJA), *[(t, pose(pel=V((0, .06, z)), pit=pit, hpit=h, pieI=V((.15, -.26, 0)), pieIy=4, pieD=V((-.15, .46, .02)), pieDy=-6, talD=66, manoD=V((-.005, -.40, .955)), manoI=V((.02, -.40, 1.04)))) for t, z, pit, h in ((.62, -.46, 8, 12), (1.0, -.47, 10, 24), (1.55, -.47, 10, 25))],
        (1.90, pose(**EMPUNA(-.10, -1, .10, panza=V((-1, 0, 0))), pel=V((0, -.04, -.22)), pit=5, hpit=2, pieI=V((.15, -.26, 0)), pieD=V((-.15, .30, .02)), pieDy=-14, talD=40, manoD=V((-.24, -.46, 1.24)), codoD=V((-.9, .4, -.3)), dedosD=V((.3, -1, .1)), manoI=V((.24, -.44, 1.14)), dedosI=V((.1, -1, 0)), garraI=.3, abreD=20, abreI=14)),
        *[(t, pose(**{**al_cielo, 'pel': V((0, -.03, z)), 'pit': -7, 'hpit': h, 'pieI': V((.15, -.26, 0)), 'pieD': V((-.16, .16, 0)), 'pieDy': -30, 'manoD': V((-.30, -.20, x))})) for t, z, h, x in ((2.20, -.05, -12, 1.90), (2.35, -.045, -14, 1.92), (3.10, -.05, -12, 1.90))],
        (3.55, pose(**EMPUNA(-.10, -1, -.05, panza=V((-1, 0, 0))), pel=V((0, 0, -.04)), manoD=V((-.24, -.42, 1.16)), codoD=V((-.9, .5, -.2)), dedosD=V((.4, -1, -.2)), manoI=V((.22, -.40, 1.14)), dedosI=V((-.2, -1, 0)), garraI=.3, abreD=14, abreI=10)), (4.0, BAJA)]),
    'federico': ('federico', 4.2, lambda: [(0, BAJA), (.30, mando(manoI=V((.26, -.32, 1.24)), asta=V((.1, -.4, 1)), dedosI=V((.1, -1, .2)), yaw=-2, hpit=2)), (.70, mando()), (2.05, mando(manoI=V((.10, -.72, 1.49)))), (2.40, mando(manoI=V((.27, -.24, 1.98)), codoI=V((1, .1, -.3)), asta=V((-.05, .25, 1)), dedosI=V((0, -.25, 1)), senala=0, garraI=.12, yaw=2, pit=-5, hpit=-3)),
        (2.56, mando(manoI=V((.27, -.22, 1.99)), codoI=V((1, .1, -.3)), asta=V((-.05, .25, 1)), dedosI=V((0, -.25, 1)), senala=0, garraI=.12, yaw=2, pit=-5, hpit=-3)), (2.74, mando(pit=5, yaw=-10, pel=V((0, -.06, -.04)), manoI=V((.10, -.76, 1.40)))), (3.50, mando(pit=4, yaw=-9, pel=V((0, -.05, -.035)), manoI=V((.10, -.75, 1.41)))), (4.2, BAJA)]),
    # «Hierro y sangre»: la izquierda suelta el pomo, saca el tratado de detrás del cinto, se lo enseña al rival y lo tira a sus pies; suelta a los 2,02 s. Luego coge el sable, y la carga es «hierro»
    'bismarck': ('bismarck', 2.8, lambda: (lambda m: [(0, {**BAJA, 'toma': 0}), (.26, m(manoI=V((.34, -.18, 1.00)), codoI=V((.7, .8, -.2)), asta=V((-.3, -.8, .5)), garraI=.35, toma=0, yaw=-4)), (.52, m(manoI=V((.31, .16, .98)), codoI=V((.7, .8, -.1)), asta=V((-.1, -.3, 1)), garraI=.35, toma=0, yaw=6)), (.62, m(manoI=V((.31, .16, .98)), codoI=V((.7, .8, -.1)), asta=V((-.1, -.3, 1)), yaw=6)),
        (.86, m(manoI=V((.38, -.30, 1.08)), codoI=V((.6, .8, -.4)), asta=V((0, -.35, 1)))), (1.14, m(yaw=-10, pel=V((0, -.02, -.02)))), (1.68, m(yaw=-12, pel=V((0, -.03, -.02)), manoI=V((.20, -.66, 1.42)), hpit=2)), (1.90, m(yaw=2, pit=-3, manoI=V((.38, -.42, 1.40)), codoI=V((.7, .6, -.5)), asta=V((-.05, .35, 1)))), (2.05, m(yaw=-10, pit=6, hpit=6, pel=V((0, -.05, -.05)), manoI=V((.28, -.70, 1.10)), codoI=V((.7, .6, -.4)), asta=V((-.05, -.75, .6)), garraI=.15, toma=0)),
        (2.24, m(yaw=-8, pit=7, hpit=7, pel=V((0, -.05, -.05)), manoI=V((.36, -.36, .86)), codoI=V((.6, .85, -.1)), asta=V((.05, -1, .15)), garraI=.3, toma=0)), (2.48, pose(pel=V((0, 0, -.03)), yaw=0, toma=0, **{**SABLE_B, 'manoD': V((-.18, -.36, 1.02)), 'lanza': V((.15, -.75, -.55)), 'garraD': .9})), (2.8, pose(**SABLE_B, toma=0))])(lambda **k: pose(**{**dict(hyaw=0, natI=1, manoI=V((.20, -.64, 1.38)), codoI=V((.6, .5, -.7)), asta=V((-.04, -.05, 1)), garraI=.62, toma=1), **k}))),
    # el granadero baja el mosquete del hombro, apunta, dispara en FUEGO y se queda mirando el humo
    'granadero': ('granadero', 2.8, lambda: [(0, BAJA), (.26, pose(junta=.5, manoD=V((-.16, -.33, 1.18)), lanza=V((.05, -.02, 1)), panza=V((0, -1, 0)), manoI=V((.10, -.34, 1.34)), codoI=V((.9, .3, -.5)), asta=V((.1, -.1, 1)), dedosI=V((-.5, -.8, .1)))), (.70, pose(**APUNTA_G)), (1.30, pose(**APUNTA_G)), (1.36, pose(**{**APUNTA_G, 'pel': V((0, .05, -.03)), 'pit': -5, 'manoD': V((-.075, -.13, 1.53)), 'lanza': V((0, -1, .12))})), (1.60, pose(**APUNTA_G)), (2.05, pose(**APUNTA_G)), (2.8, pose(**{**APUNTA_G, 'manoD': V((-.14, -.26, 1.20)), 'lanza': V((.35, -.80, .55)), 'hpit': 0, 'pyaw': -20, 'yaw': -10}))]),
    # Día D: se echa el Garand a la cara y dispara cuatro veces, cada CADA segundos desde el PRIMERO; los mismos números de lancha.ts
    'arcabucero': ('arcabucero', 2.2, lambda: [(0, BAJA), (.46, pose(**ENCARA)), (1.13, pose(**ENCARA)), (1.20, pose(**{**ENCARA, 'pel': V((0, .05, -.04)), 'pit': -5, 'manoD': V((-.075, -.13, 1.53)), 'lanza': V((.0, -1, .13))})), (1.42, pose(**ENCARA)), (1.60, pose(**ENCARA)), (2.2, BAJA)]),
    # sostiene el hierro con las tenazas sobre el yunque y lo golpea tres veces. El yunque lo pone poderes.ts, a un paso por delante
    'hefesto': ('hefesto', 3.0, lambda: [(0, BAJA), *[k for t in (.42, .96, 1.50) for k in ((t, forja(alza=1)), (t + .22, forja(alza=0)), (t + .30, forja(alza=.06)))], (2.20, forja(alza=.45)), (3.0, BAJA)]),
    # llama al yunque con las tenazas mientras echa atrás el martillo y lo descarga según cae: los dos golpes son uno, en 1,04
    'hefesto1': ('hefesto', 2.1, lambda: [(0, BAJA), (.32, pose(pel=V((0, .04, -.05)), pyaw=-10, yaw=-10, pit=-6, hyaw=6, hpit=-18, manoI=V((.32, -.34, 1.80)), codoI=V((.9, .2, -.4)), asta=V((.05, -.05, 1)), manoD=V((-.44, -.16, 1.30)))),
        (.64, forja(alza=1, pel=V((0, .06, -.04)), pyaw=-16, yaw=-16, pit=-10, hyaw=8, hpit=-12, manoD=V((-.40, .0, 1.80)), lanza=V((.03, .30, .95)), manoI=V((.26, -.52, 1.62)), asta=V((-.10, -.40, .90)))),
        (.80, forja(alza=1, pel=V((0, .02, -.02)), pyaw=-14, yaw=-18, pit=-12, hyaw=6, hpit=-2, manoD=V((-.38, .02, 1.86)), lanza=V((.03, .36, .93)), manoI=V((.50, -.42, 1.34)), codoI=V((.8, .4, -.4)), asta=V((.15, -.40, .90)))),
        (.93, forja(alza=.6, yaw=0, pit=4, manoD=V((-.30, -.50, 1.62)), lanza=V((.05, -.34, .94)), **aparta)),
        (1.04, forja(alza=0, pit=24, pyaw=8, yaw=20, **aparta)), (1.14, forja(alza=.02, pit=25, pyaw=8, yaw=20, **aparta)), (1.36, forja(alza=.16, pit=16, **aparta)), (2.1, BAJA)]),
    # se eleva con los brazos abiertos al cielo y los deja caer con la tormenta
    'hercules': ('hercules', 5.5, lambda: (lambda g, hinca, tira: [(0, BAJA), (.22, g(-.03, .05, -.10, -18, -10, -2, manoD=V((-.38, -.12, 1.66)), lanza=V((-.10, .74, .55)), manoI=V((.36, -.34, 1.12)), pieD=V((-.24, .20, 0)))),
        (.46, g(-.02, .05, -.04, -22, -18, -10, manoD=V((-.36, .02, 1.96)), codoD=V((-1, 0, 0)), lanza=V((-.05, .85, .25)), manoI=V((.32, -.46, 1.36)), pieI=V((.20, -.28, .10)), talI=-8, pieD=V((-.24, .20, 0)))),
        (.63, g(0, -.10, -.12, 0, 0, 10, manoD=V((-.32, -.58, 1.60)), codoD=V((-1, 0, 0)), lanza=V((-.10, -.45, .90)), manoI=V((.46, -.20, 1.10)), pieI=V((.21, -.48, .01)), pieD=V((-.24, .20, 0)), talD=10)),
        (.69, g(0, -.14, -.22, 5, 8, 28, hpit=4, manoD=V((-.36, -.64, 1.10)), codoD=V((-1, 0, 0)), lanza=V((-.07, -1, -.15)), manoI=V((.50, -.04, 1.04)), codoI=V((.6, 1, 0)), pieD=V((-.24, .20, 0)), talD=15)),
        (.74, hinca(-.30, 42)), (.92, hinca(-.33, 45)),  # la clava se queda clavada: la sujeta duodecimo() en poderes.ts hasta que la vuelve a coger
        (1.12, g(.02, -.10, -.32, 0, 2, 38, hpit=10, garraD=.5, garraI=.6, manoD=V((-.24, -.42, .70)), codoD=V((-.8, .6, .1)), lanza=V((-.10, -.80, -.30)), manoI=V((.20, -.44, .70)), codoI=V((.8, .6, .1)), asta=V((0, -.8, -.3)))),
        (1.44, g(-.05, .18, -.24, -26, -28, 12, garraI=1, manoD=V((-.48, .20, .88)), codoD=V((-.7, 1, .3)), lanza=V((-.20, -.70, -.40)), manoI=V((-.14, -.18, .94)), codoI=V((.8, -.3, -.3)), asta=V((-.30, -.70, -.30)), talI=-10)),
        (1.56, g(-.03, .06, -.24, -14, -20, 14, garraI=1, manoD=V((-.44, -.10, .92)), codoD=V((-.8, .8, 0)), lanza=V((-.05, -.70, .20)), manoI=V((-.04, -.46, 1.02)), codoI=V((.8, -.1, -.5)), asta=V((-.30, -.60, .20)))),
        (1.74, g(0, -.24, -.18, 14, 20, 20, garraD=.2, garraI=.2, manoD=V((-.16, -.92, 1.34)), codoD=V((-.8, .2, -.8)), lanza=V((.45, -.10, .9)), manoI=V((.22, -.92, 1.38)), codoI=V((.8, .2, -.8)), asta=V((-.45, -.10, .9)), talD=28)),
        (1.98, tira(0, -.28, -.26, 10, 12, 34, (-.12, -.84, .92), hpit=4, junta=.8, talD=24)),  # el peso de las cadenas al caer se lo lleva hacia delante
        (2.16, tira(0, -.24, -.27, 8, 8, 33, (-.12, -.82, .88), hpit=4, talD=14)), (2.42, tira(0, -.08, -.26, 2, 2, 16, (-.13, -.70, .96), pieD=V((-.26, .42, .04)))), (2.72, tira(-.02, .14, -.28, -4, -4, -6, (-.15, -.46, 1.06), pieD=V((-.27, .48, 0)))),
        *[(2.84 + .06 * i, tira(-.02, .20 + .008 * i, -.32 - .003 * i + (.006 if i % 2 else -.004), -6, -5 + (1.5 if i % 2 else -1), -13 - i * .7, (-.16, -.40 + .006 * i, 1.06 + (.006 if i % 2 else -.006)), hpit=-4 - i, pieD=V((-.27, .48, 0)))) for i in range(7)],  # tensas: tiembla del esfuerzo y aún no se mueve nada
        (3.62, tira(-.03, .32, -.35, -16, -12, -19, (-.24, -.12, 1.03), hpit=-13, pieD=V((-.27, .48, 0)))), (4.15, tira(-.04, .35, -.36, -22, -18, -20, (-.29, .06, 1.01), hpit=-15, pieD=V((-.27, .48, 0)))), (4.40, tira(-.04, .34, -.35, -22, -18, -18, (-.29, .05, 1.01), hpit=-10, pieD=V((-.27, .48, 0)))),
        (4.62, g(0, -.02, -.18, -4, 0, 18, garraD=.3, manoD=V((-.38, -.48, .90)), codoD=V((-.8, .2, .1)), lanza=V((-.05, -.95, -.25)), manoI=V((.38, -.22, .98)), pieD=V((-.25, .30, .04)))), (4.80, hinca(-.27, 38)), (4.90, hinca(-.26, 36)),
        (5.12, g(-.03, -.02, -.12, -12, -10, 2, manoD=V((-.42, -.48, 1.18)), lanza=V((-.10, -.70, .60)), manoI=V((.40, -.22, 1.02)), pieI=V((.20, -.34, .04)), pieD=V((-.23, .20, .02)))), (5.30, g(-.02, .02, -.08, -14, -4, -2, manoD=V((-.38, -.32, 1.56)), lanza=V((-.10, .55, .80)), pieD=V((-.23, .20, .02)))), (5.5, BAJA)])(
        g := lambda px, py, pz, py_, y_, pit, **k: pose(**{**dict(pel=V((px, py, pz)), pyaw=py_, yaw=y_, pit=pit, hyaw=0, hpit=0, pieI=V((.21, -.48, 0)), pieD=V((-.25, .34, 0))), **k}),
        lambda z, pit: g(0, -.16, z, 8, 14, pit, hpit=6, manoD=V((-.40, -.50, .62)), codoD=V((-.8, -.5, .1)), lanza=V((-.08, -.70, -.70)), manoI=V((.50, .06, 1.02)), codoI=V((.6, 1, 0)), pieD=V((-.24, .20, 0)), talD=18),
        lambda px, py, pz, py_, y_, pit, mano, **k: g(px, py, pz, py_, y_, pit, **{**dict(junta=1, sep=.27, garraI=1, manoD=V(mano), codoD=V((-.6, .9, -.2)), lanza=V((.05, -1, .30)), codoI=V((.8, .1, -.7))), **k}))),
    'zeus1': ('zeus', 2.8, lambda: [(0, BAJA), (.30, pose(pel=V((0, .02, -.16)), pit=14, hpit=14, manoD=V((-.38, -.32, 1.0)), lanza=V((.06, -.60, .80)), manoI=V((.36, -.30, .94)))),
        *[(t, pose(alto=z, pel=V((0, 0, 0)), pyaw=0, yaw=0, pit=-12, hyaw=0, hpit=-20, manoD=V((-.58, -.12, 1.84 + d)), codoD=V((-.6, .3, -.8)), lanza=V((-.10, 1, .20)), manoI=V((.58, -.12, 1.84 + d)), codoI=V((.6, .3, -.8)), garra=.1, pieI=V((.11, -.02, .02)), talI=38, pieD=V((-.11, .06, .06)), talD=46)) for t, z, d in ((.80, .30, 0), (1.25, .38, .05))],
        *[(t, pose(pel=V((0, -.10, z)), pit=26, hyaw=0, hpit=0, manoD=V((-.36, -.62, 1.0)), codoD=V((-.8, .4, -.3)), lanza=V((.05, -.62, .78)), manoI=V((.36, -.62, .92)), codoI=V((.8, .4, -.3)), pieI=V((.18, -.36, 0)), pieD=V((-.18, .24, 0)), talD=20)) for t, z in ((1.50, -.24), (1.95, -.26))], (2.8, BAJA)]),
    # alza la espada y señala el frente: que avancen las legiones
    'cesar': ('cesar', 2.2, lambda: [(0, BAJA), (.42, pose(pel=V((0, .06, -.02)), pit=-8, hpit=-10, yaw=-14, manoD=V((-.30, .02, 1.98)), codoD=V((-1, .2, 0)), lanza=V((0, .10, 1)), manoI=V((.40, -.14, 1.04)))), (.62, pose(pel=V((0, .06, -.02)), pit=-9, hpit=-12, yaw=-16, manoD=V((-.30, .04, 2.0)), codoD=V((-1, .2, 0)), lanza=V((0, .16, 1)), manoI=V((.40, -.14, 1.04)))),
        *[(t, pose(pel=V((0, -.22, -.11)), pyaw=0, yaw=22, pit=6, hyaw=0, hpit=-2, pieI=V((.14, -.46, 0)), talD=18, manoD=V((-.10, -.84, 1.54)), codoD=V((-1, .1, -.2)), lanza=V((.04, -1, .10)), manoI=V((.46, .06, 1.10)))) for t in (.86, 1.45)], (2.2, BAJA)]),
    # rompe la guardia con un revés y clava
    'cesar1': ('cesar', 2.1, lambda: [(0, BAJA), (.30, pose(pyaw=-4, yaw=36, pel=V((0, .04, -.07)), manoD=V((.26, -.42, 1.46)), codoD=V((-.7, -.3, -.6)), lanza=V((.60, .50, .50)))), (.52, pose(pel=V((0, -.14, -.10)), pyaw=-16, yaw=-22, pit=4, pieI=V((.14, -.40, 0)), manoD=V((-.66, -.40, 1.30)), lanza=V((-.70, -.70, .10)), manoI=V((.30, -.50, 1.26)))),
        (.68, pose(pel=V((0, -.08, -.12)), pyaw=-28, yaw=-20, pit=2, pieI=V((.14, -.40, 0)), manoD=V((-.46, .12, 1.18)), codoD=V((-.6, .8, .1)), lanza=V((.12, -1, .02)), manoI=V((.26, -.62, 1.34)))),
        (.88, pose(**{**FONDO, 'manoD': V((-.04, -1.08, 1.22)), 'codoD': V((-1, .1, -.2)), 'lanza': V((.04, -1, .10)), 'manoI': V((.50, .10, 1.14))})), (1.25, pose(**{**FONDO, 'pel': V((0, -.44, -.23)), 'manoD': V((-.04, -1.12, 1.24)), 'codoD': V((-1, .1, -.2)), 'lanza': V((.04, -1, .16)), 'manoI': V((.50, .10, 1.12))})), (1.62, vuelve), (2.1, BAJA)]),
    # Excalibur recoge la luz en alto y baja con ella
    'arturo': ('arturo', 2.4, lambda: [(0, BAJA), *[(t, pose(pel=V((0, .03, 0)), pit=-9, hpit=-20, hyaw=0, yaw=2, manoD=V((-.20, -.12, 2.02 + d)), codoD=V((-1, .1, -.1)), lanza=V((.02, -.04, 1)), manoI=V((.48, -.24, 1.12)), escudo=V((.8, -.6, .1)))) for t, d in ((.45, 0), (.88, .03))],
        (1.02, pose(alto=.16, pel=V((0, .06, -.02)), pyaw=-22, yaw=-14, pit=-14, hpit=4, manoD=V((-.24, .12, 1.96)), codoD=V((-.9, .2, .1)), lanza=V((.10, .85, .50)), manoI=V((.28, -.46, 1.34)), pieI=V((.14, -.34, .14)), talI=-10, pieD=V((-.15, .24, .06)), talD=40)),
        *[(t, pose(**{**FONDO, 'pel': V((0, -.44, z)), 'pit': 30, 'manoD': V((.0, -.94, .92)), 'codoD': V((-1, .1, .1)), 'lanza': V((.10, -.94, -.34)), 'manoI': V((.54, -.20, 1.0)), 'escudo': V((.9, -.3, .2))})) for t, z in ((1.22, -.28), (1.55, -.30))], (1.92, vuelve), (2.4, BAJA)]),
    # abre las alas, se eleva y tiende la lanza al elegido
    'valquiria': ('valquiria', 2.6, lambda: [(0, BAJA), (.28, pose(pel=V((0, .02, -.18)), pit=16, hpit=12, ala=-22, pliega=30, manoI=V((.30, -.36, .98)))),
        *[(t, pose(alto=z, pel=V((0, 0, 0)), pyaw=0, yaw=0, pit=-10, hyaw=0, hpit=-10, ala=al, pliega=-6, manoD=V((-.36, -.20, 1.86)), codoD=V((-1, .2, -.2)), lanza=V((-.02, -.06, 1)), manoI=V((.56, -.36, 1.46)), codoI=V((.8, .5, -.4)), garra=.2, pieI=V((.09, -.02, .02)), talI=40, pieD=V((-.09, .08, .07)), talD=50)) for t, z, al in ((.66, .34, 42), (.92, .42, 8), (1.18, .44, 40), (1.46, .42, 12), (1.72, .36, 36))],
        (2.02, pose(pel=V((0, .02, -.14)), pit=8, ala=20, pliega=10)), (2.6, BAJA)]),
    # se echa atrás entre el humo de las mechas y descarga dos tajos
    'barbanegra': ('barbanegra', 2.2, lambda: [(0, BAJA), (.34, pose(pel=V((0, .08, -.04)), pit=-16, hpit=-16, hyaw=0, manoD=V((-.66, .06, 1.44)), codoD=V((-.6, .8, 0)), lanza=V((-.50, .30, .80)), manoI=V((.62, -.10, 1.40)), codoI=V((.6, .7, -.4)), garra=.4)), (.50, alza),
        (.68, pose(**{**FONDO, 'manoD': V((.10, -.86, 1.10)), 'codoD': V((-1, .1, -.1)), 'lanza': V((.55, -.80, -.10)), 'yaw': 34})), (.84, pose(pel=V((0, -.26, -.12)), pyaw=14, yaw=40, pit=0, pieI=V((.14, -.62, 0)), talD=26, manoD=V((.32, -.40, 1.56)), codoD=V((-.6, -.4, -.4)), lanza=V((.70, .45, .55)), manoI=V((.50, .0, 1.12)))),
        (1.02, pose(**{**FONDO, 'pyaw': -14, 'yaw': -16, 'manoD': V((-.52, -.78, 1.14)), 'codoD': V((-.8, .4, -.2)), 'lanza': V((-.72, -.70, -.05))})), (1.35, pose(**{**FONDO, 'pyaw': -18, 'yaw': -20, 'manoD': V((-.62, -.66, 1.06)), 'codoD': V((-.8, .4, -.2)), 'lanza': V((-.86, -.48, -.14))})), (1.70, vuelve), (2.2, BAJA)]),
    # voltea el bastón, salta y lo descarga cuando ha crecido
    'wukong': ('wukong', 2.3, lambda: [(0, BAJA), (.28, pose(pel=V((0, .02, -.28)), pit=22, hpit=6, manoD=V((-.30, -.24, .92)), lanza=V((.60, .10, .75)))),
        (.60, pose(alto=.74, pel=V((0, .02, 0)), pit=-14, hpit=16, giro=-20, manoD=V((-.20, .02, 1.74)), codoD=V((-.9, .2, .2)), codoI=V((.9, .2, .2)), lanza=V((.10, .25, .95)), pieI=V((.17, -.30, .34)), talI=20, pieD=V((-.17, .22, .26)), talD=66)),
        (.80, pose(alto=.66, pel=V((0, .02, 0)), pit=-16, hpit=18, manoD=V((-.18, .10, 1.76)), codoD=V((-.9, .2, .2)), codoI=V((.9, .2, .2)), lanza=V((.08, .55, .80)), pieI=V((.17, -.32, .30)), talI=16, pieD=V((-.17, .26, .22)), talD=66)),
        *[(t, pose(pel=V((0, -.16, z)), ppit=8, pit=30, hpit=-6, yaw=8, manoD=V((-.10, -.44, .84)), lanza=V((.05, -1, -.22)), pieI=V((.24, -.42, 0)), pieD=V((-.24, .28, .02)), talD=48)) for t, z in ((1.02, -.40), (1.45, -.42))], (2.3, BAJA)]),
    # frena, se cuelga el fusil, recoge el asta del suelo y tira de ella él solo, que no puede; en el 1,7 se le unen los demás y la levantan entre todos
    'marine': ('marine', 5.8, lambda: [(0, izar(0, pel=V((0, .10, -.10)), pit=-7, hpit=6, manoD=V((-.17, -.32, 1.10)), codoD=V((-.8, .6, -.3)), canon=V((.62, -.30, .72)), lomo=V((-.5, -.7, .3)), sosten=1)), (.24, izar(0, pel=V((0, -.01, -.09)), pit=5, manoD=V((-.20, -.30, 1.20)), canon=V((.36, -.10, .93)), lomo=V((-.6, -.4, .3)), sosten=.6)),
        (.48, izar(0, colgado=.45, suelta=.3, pel=V((0, .02, -.04)), hpit=8, hyaw=12, manoD=V((-.36, -.06, 1.36)), codoD=V((-.9, .5, -.2)), canon=V((-.05, .25, 1)), lomo=V((-.2, 1, 0)))), (.70, izar(0, colgado=1, suelta=1, pel=V((0, .02, -.08)), pit=10, hyaw=12, hpit=14, manoD=V((-.38, .03, 1.06)), codoD=V((-.6, .8, 0)), lanza=V((-.1, -.4, 1)))),
        *[(t, izar(k, **{**AGACHA, 'pel': V((0, y, z)), 'pit': pit, **m})) for t, k, y, z, pit, m in ((.84, .15, .02, -.24, 26, dict(pieI=V((.18, -.18, .05)), pieD=V((-.19, .15, 0)))), (1.02, .92, .02, -.50, 40, {}), (1.20, 1, .02, -.53, 43, {}), (1.36, 1, .06, -.50, 38, dict(hpit=2)), (1.66, 1, .08, -.33, 22, dict(hpit=0, rol=4)))],
        *[(t, izar(1, **{**EMPUJA, 'pel': V((0, y, z)), 'pit': pit, 'hpit': h, 'rol': rol, 'yaw': 10 + 2 * rol})) for t, y, z, pit, h, rol in ((1.86, .06, -.25, 16, 0, 3), (2.12, .02, -.33, 28, 8, -3), (2.33, .04, -.36, 32, 2, -2), (2.78, -.05, -.19, 21, -12, 3), (3.04, 0, -.24, 26, -10, 2), (3.20, .02, -.28, 30, -10, -1), (3.70, -.11, -.15, 22, -20, -3), (3.90, -.07, -.21, 27, -18, -1), (4.25, -.10, -.17, 24, -20, 0), (4.8, -.08, -.19, 25, -20, 1))],
        (5.02, izar(0, colgado=1, suelta=1, pel=V((0, .02, -.10)), pit=6, hpit=-10, manoD=V((-.34, -.14, 1.10)), manoI=V((.24, -.34, 1.16)), pieI=V((.165, -.24, .04)), talI=14, pieD=V((-.175, .24, .0)), pieDy=-24, talD=16)), (5.20, izar(0, colgado=1, suelta=1, pel=V((0, .01, -.05)), hpit=-4, manoD=V((-.38, -.04, 1.08)), codoD=V((-.7, .8, 0)), pieD=V((-.17, .15, .05)), talD=14)),
        *[(t, izar(0, colgado=1, suelta=1, manoD=V((-.37, -.05, 1.06)), codoD=V((-.7, .7, -.1)), lanza=V((-.1, -.5, 1)), manoI=V((.36, -.10, 1.06)), codoI=V((.8, .6, -.1)))) for t in (5.40, 5.8)]], reloj(0, 5.8)),
}
HABILIDADES.update({f'iwo{i + 1}': ('marine', 3.6, lambda m=m: monumento(*m), reloj(1.7, 3.6)) for i, m in enumerate(MONUMENTO)})
for n, (quien, dur, ps, *extra) in HABILIDADES.items():
    if quien == PERSONAJE: hacer(n, dur, ps(), *extra)

# --- gestos que comparten los demás: cada uno los hace con su arma y su postura. El segundo del impacto está en GESTOS, en poderes.ts
def y(p, **k):
    """La pose p con cambios."""
    p = {**p, **k}; return {c: None if c in ('lanza', 'escudo', 'asta') and not BASE[c] else p[c] for c in BASE}  # nadie empuña lo que no lleva
def salto():
    aire = dict(alto=.50, pel=V((0, .04, 0)), pit=-14, hpit=14, pieI=V((.15, -.28, .24)), talI=22, pieD=V((-.15, .28, .18)), talD=62); cae = dict(pel=V((0, -.44, -.32)), pit=28)
    return [(0, BAJA), (.34, pose(pel=V((0, .04, -.25)), pit=18, hpit=6)), (.72, y(alza, **aire)), (.90, y(alza, **{**aire, 'alto': .44})), (1.10, y(golpe, **cae)), (1.50, y(hunde, **cae)), (1.85, vuelve), (2.2, BAJA)]
def combo():
    dos = dict(asta=V((.10, -.95, .20)), manoI=V((.10, -.90, 1.24))) if PERSONAJE == 'musashi' else dict(asta=V((.05, 0, 1)), manoI=V((.14, -.62, 1.44))) if PERSONAJE == 'bonny' else {}
    return [(0, BAJA), (.34, alza), (.46, alza), (.66, y(golpe, manoD=V((.10, -.86, 1.12)), lanza=V((.55, -.80, -.10)), yaw=34)), (.82, y(vuelve, pel=V((0, -.26, -.12)), pyaw=14, yaw=40, pit=0, pieI=V((.14, -.62, 0)), talD=26, manoD=V((.30, -.42, 1.48)), codoD=V((-.6, -.4, -.4)), lanza=V((.70, .35, .60)))),
            (1.0, y(golpe, **{**FONDO, 'pyaw': -14, 'yaw': -16, 'manoD': V((-.52, -.78, 1.14)), 'codoD': V((-.8, .4, -.2)), 'lanza': V((-.72, -.70, -.05)), **dos})), (1.30, y(golpe, **{**FONDO, 'pyaw': -18, 'yaw': -20, 'manoD': V((-.60, -.66, 1.06)), 'codoD': V((-.8, .4, -.2)), 'lanza': V((-.86, -.48, -.14)), **dos})), (1.65, vuelve), (2.1, BAJA)]
def estocada():
    m = .60 if PERSONAJE in AMBAS else 1.06; atras = dict(pel=V((0, .10, -.12)), pyaw=-34, yaw=-16, manoD=V((-.44, .22, 1.24)), codoD=V((-.6, .8, .1)), lanza=V((.10, -1, .03)))
    return [(0, BAJA), (.36, y(alza, **atras)), (.60, y(alza, **{**atras, 'pel': V((0, .13, -.14))})), (.80, y(golpe, **{**FONDO, 'pel': V((0, -.46, -.24)), 'manoD': V((-.06, -m, 1.30)), 'codoD': V((-1, .1, -.2)), 'lanza': V((.04, -1, -.03))})), (1.15, y(golpe, **{**FONDO, 'pel': V((0, -.50, -.26)), 'manoD': V((-.06, -m - .04, 1.28)), 'codoD': V((-1, .1, -.2)), 'lanza': V((.04, -1, -.05))})), (1.5, vuelve), (1.9, BAJA)]
def giro():
    barre = dict(manoD=V((-.22, -.52, 1.16)), lanza=V((.62, -.78, -.05)), pit=6); fin = lambda p: {**p, 'giro': -360}
    return [(0, BAJA), (.34, pose(pel=V((0, .04, -.16)), yaw=-38, pit=6, manoD=V((-.36, -.20, 1.14)), lanza=V((-.10, .30, .95)))), (.58, pose(**barre, giro=-170, alto=.05, pel=V((0, 0, -.12)))), (.85, fin(pose(**{**barre, 'yaw': 18, 'pel': V((0, -.26, -.18)), 'pieI': V((.15, -.52, 0)), 'talD': 26, 'lanza': V((.30, -.95, -.10))}))), (1.20, fin(pose(**{**barre, 'yaw': 30, 'pel': V((0, -.28, -.20)), 'pieI': V((.15, -.52, 0)), 'talD': 28, 'lanza': V((.70, -.70, -.16))}))), (1.6, fin(vuelve)), (2.0, fin(BAJA))]
def grito():
    ruge = dict(boca=1.45) if PERSONAJE == 'momia' else {}
    planta = lambda d: pose(**y(BASE, **ruge, pel=V((0, -.08, -.16)), pyaw=-4, yaw=2, pit=-10 + d, hyaw=5 * d, hpit=-18 + d, pieI=V((.22, -.34, 0)), pieIy=14, pieD=V((-.24, .20, 0)), manoI=V((.22, -.56, 1.26)) if BASE['escudo'] else BASE['manoI'] + V((.26, -.06, .40)), escudo=V((.10, -.98, .12)), manoD=BASE['manoD'] + (V((0, -.08, .16)) if PERSONAJE in AMBAS else V((-.22, .02, .30)))))
    return [(0, BAJA), (.36, pose(pel=V((0, .03, -.20)), pit=22, hpit=20)), *[(t, planta(d)) for t, d in ((.66, 0), (.80, 2), (.94, -2), (1.08, 2), (1.22, -1), (1.40, 0))], (2.1, BAJA)]
def invoca(): return [(0, BAJA), (.36, pose(pel=V((0, .02, -.14)), pit=12, hpit=14)), (.80, arriba), (1.10, y(arriba, pit=-11, hpit=-18)), (1.45, arriba), (2.3, BAJA)]
def conjuro():
    recta = {} if BASE['lanza'] is None else dict(lanza=V((.02, -.05, 1))); suelta = dict(pel=V((0, -.20, -.09)), pyaw=-22, yaw=-16, pit=8, hyaw=0, hpit=4, pieI=V((.14, -.44, 0)), talD=16, manoI=V((.10, -.74, 1.42)), codoI=V((.8, .5, -.3)), garra=.15, **recta)
    return [(0, BAJA), (.40, pose(pel=V((0, .03, -.12)), pit=12, hpit=14, manoI=V((.16, -.42, 1.10)), codoI=V((.9, .3, -.3)), **recta)), (.76, pose(pel=V((0, .08, -.03)), pyaw=-4, yaw=20, pit=-9, hpit=-12, hyaw=0, manoI=V((.44, .06, 1.72)), codoI=V((.8, .5, -.2)), garra=.3, **recta)), (1.0, y(BAJA, **suelta)), (1.50, y(BAJA, **{**suelta, 'manoI': V((.10, -.76, 1.38))})), (2.4, BAJA)]
def disparo(): return [(0, BAJA), (.40, alza), (.80, y(alza, pit=alza['pit'] - 4)), (.95, golpe), (1.30, {**golpe, **E_['hunde']}), (1.9, BAJA)]
def ordena():
    """Alza el arma y señala al frente."""
    arma = lambda v: {} if BASE['lanza'] is None else dict(lanza=v if PERSONAJE not in PISTOLAS else V((.05, .02, 1)))
    al = pose(pel=V((0, .05, -.02)), pyaw=-20, yaw=-8, pit=-8, hpit=-6, hyaw=0, manoD=V((-.26, -.02, 1.98)), codoD=V((-1, .2, 0)), **arma(V((-.04, .10, 1)))); fr = dict(pel=V((0, -.22, -.12)), pyaw=0, yaw=20, pit=8, hyaw=0, hpit=0, manoD=V((-.10, -.86, 1.52)), codoD=V((-1, .1, -.2)), pieI=V((.14, -.48, 0)), pieIy=4, talD=18, **arma(V((.02, -1, .14))))
    return [(0, BAJA), (.40, al), (.54, al), (.80, pose(**fr)), (1.10, pose(**{**fr, 'manoD': V((-.10, -.88, 1.50))})), (1.65, pose(**fr)), (2.3, BAJA)]
PISTOLAS = 'drake sherman'.split()
def triple():
    """Tres estocadas seguidas: a los 0,5, 0,9 y 1,3 segundos."""
    atras = y(alza, pel=V((0, -.10, -.14)), pyaw=-24, yaw=-10, manoD=V((-.40, .04, 1.26)), codoD=V((-.6, .8, .1)), lanza=V((.08, -1, .03))); pincha = lambda x, z: y(golpe, **{**FONDO, 'pel': V((0, -.42, -.22)), 'manoD': V((x, -1.04, z)), 'codoD': V((-1, .1, -.2)), 'lanza': V((x * .3, -1, (z - 1.3) * .4))})
    paso_ = y(atras, pieI=V((.13, -.62, 0)), pel=V((0, -.24, -.16)), talD=22)
    return [(0, BAJA), (.30, atras), (.50, pincha(-.06, 1.30)), (.70, paso_), (.90, pincha(.06, 1.48)), (1.10, paso_), (1.30, pincha(-.12, 1.12)), (1.55, pincha(-.12, 1.10)), (1.85, vuelve), (2.2, BAJA)]
def sema():
    """Gira tres vueltas con una mano al cielo y otra a la tierra."""
    k = dict(pel=V((0, 0, 0)), pit=-3, hyaw=0, hpit=-8, rol=4, manoD=V((-.52, -.10, 1.72)), codoD=V((-.6, .3, -.7)), manoI=V((.62, -.08, 1.36)), codoI=V((.6, .4, -.7)), pieI=V((.07, -.05, 0)), pieD=V((-.08, .05, 0)), garra=.1)
    return [(0, BAJA), (.35, pose(**{**k, 'giro': -20})), *[(.35 + i * .25, pose(**k, giro=-20 - g)) for i, g in enumerate((110, 300, 490, 680, 850, 980), 1)], (2.15, pose(**k, giro=-1080)), (2.6, pose(giro=-1080))]
def tamborea():
    pega = {**golpe, 'pit': 4}; sube = y(alza, manoI=V((.24, -.40, 1.34)))
    return [(0, BAJA), (.24, sube), (.38, pega), (.52, sube), (.66, pega), (.95, y(alza, pit=-12, hpit=-18, manoD=V((-.34, -.16, 1.94)), lanza=V((.05, -.10, 1)), manoI=V((.40, -.24, 1.70)))), (1.45, y(alza, pit=-10, hpit=-16, manoD=V((-.34, -.16, 1.92)), lanza=V((.05, -.10, 1)), manoI=V((.40, -.24, 1.68)))), (2.3, BAJA)]
def gafas(k):
    """Se lleva la derecha a las gafas de vuelo y las pasa de la frente a los ojos (k = 0) o al revés (k = 1)."""
    g = lambda c, z, **v: pose(**{**dict(calza=c, hyaw=0, hpit=2, pit=0, garraD=.45, manoD=V((-.08, -.27, z)), codoD=V((-1, -.1, -.6)), lanza=V((-.9, 0, .45)), dedosD=V((.42, .10, .9))), **v}); alto, bajo = 1.80, 1.70
    return [(0, pose(calza=k)), (.40, g(k, bajo if k else alto)), (.48, g(k, bajo if k else alto)), (.72, g(1 - k, alto if k else bajo, hpit=-3 if k else 3)), (.82, g(1 - k, alto if k else bajo)), (1.25, pose(calza=1 - k))]
def pilota():
    """Sentado en la cabina, con la palanca en la derecha y las gafas caladas; mira abajo, a su presa, y luego remonta. Lo sube al triplano poderes.ts."""
    s = lambda **v: pose(**{**dict(calza=1, pel=V((0, .10, -.46)), pyaw=0, yaw=0, pit=4, hyaw=0, hpit=4, garraD=1, manoD=V((-.05, -.32, .98)), codoD=V((-.8, .5, -.4)), lanza=V((0, -.12, 1)), dedosD=V((.5, -1, 0)), manoI=V((.15, -.40, .86)), codoI=V((.7, .6, -.3)), asta=V((-.4, -1, .1)), dedosI=V((-.3, -.6, -.7)),
        pieI=V((.10, -.58, .06)), pieIy=0, pieD=V((-.10, -.58, .06)), pieDy=0), **v})
    return [(0, s(pit=12, hpit=14)), (.4, s(pit=13, hpit=17, manoD=V((-.05, -.37, .97)))), (.75, s(pit=-2, hpit=-6, manoD=V((-.05, -.24, .99)))), (1.1, s(pit=-4, hpit=-4, hyaw=8, manoD=V((-.07, -.24, .99)))), (2.5, s(hyaw=0))]
def descarga(): return [(0, BAJA), (.40, pose(**APUNTA)), (.93, pose(**APUNTA)), (1.0, pose(**{**APUNTA, 'pit': -3, 'manoD': V((-.10, -.17, 1.44)), 'lanza': V((.02, -1, .08))})), (1.35, pose(**APUNTA)), (1.9, BAJA)]
GESTOS = {ordena: (2.3, 'batu suntzu chingshih drake sherman tudor enrique mehmed barbarroja'), triple: (2.2, 'dartagnan'), sema: (2.6, 'derviche'), tamborea: (2.3, 'chamana'), descarga: (1.9, 'jenizaro'),
          salto: (2.2, 'templario ragnar cuauhtemoc gilgamesh rostam godofredo varego ilia carlomagno'), combo: (2.1, 'cid loki musashi viriato mulan bonny molay ricardo belisario pedro almanzor'), estocada: (1.9, 'tomoe1 boudica mirmidon almogavar cuchulainn constantino grant napoleon nelson'), giro: (2., 'tomoe guanyu'), grito: (2.1, 'legionario momia escudera inmortal terracota pelayo khutulun enkidu vercingetorix grace teutonico ivan nevski brigada wellington tariq'),
          invoca: (2.3, 'adriano odin1 ragnar1 amaterasu1 quetzalcoatl1 trajano ciro anahita hammurabi marduk justiniano catalina lincoln luis nightingale soliman abderraman'), conjuro: (2.4, 'odin amaterasu moctezuma quetzalcoatl morrigan huitzilopochtli tezcatlipoca jerjes anahita1 nuwa enheduanna matasanos hospitalario hildegarda teodora ana rasputin tubman richelieu wallada averroes'), disparo: (1.9, 'jinete ninja'), HABILIDADES['gengis'][2]: (2.2, 'subotai')}
for ps, (dur, ids) in GESTOS.items():
    for n in ids.split():
        if n.rstrip('1') == PERSONAJE: hacer(n, dur, ps())

if PERSONAJE == 'bismarck':  # la carga de «Hierro y sangre»: sablazo de arriba abajo con todo el cuerpo, a los 0,62 s
    B_ = lambda v, **k: pose(**{**SABLE_B, 'lanza': V(v), **k}); cae = B_((.06, -.95, .15), pel=V((0, -.36, -.24)), pyaw=8, ppit=8, yaw=20, pit=18, hyaw=0, hpit=-4, manoD=V((-.14, -1.26, 1.20)), codoD=V((-.6, .1, -.7)), manoI=V((.40, -.06, .66)), codoI=V((.3, .9, 0)), pieI=V((.17, -.68, 0)), pieIy=6, talD=30, pieD=V((-.19, .22, 0)), pieDy=-40)
    arriba_ = B_((-.06, .60, .75), pel=V((0, .07, -.08)), pyaw=-24, yaw=-14, pit=-9, hyaw=4, hpit=4, manoD=V((-.32, .0, 1.88)), codoD=V((-.95, .1, .1)), manoI=V((.27, -.40, 1.12)), codoI=V((.5, .8, -.5)), asta=V((-.2, -.5, .9)), pieI=V((.16, -.30, .06)), talI=-14)
    pasa = {**cae, 'pel': V((0, -.18, -.14)), 'pyaw': -8, 'yaw': 4, 'pit': 5, 'manoD': V((-.30, -.74, 1.74)), 'codoD': V((-.8, .1, -.6)), 'lanza': V((0, -.40, .90)), 'manoI': V((.37, -.22, .80)), 'pieI': V((.165, -.52, .04)), 'talD': 16}
    sube_ = B_((-.10, -.45, .85), pel=V((0, .02, -.04)), pyaw=-12, yaw=-6, manoD=V((-.44, -.46, 1.28)), codoD=V((-.6, .5, -.8)), manoI=V((.31, -.24, .96)))
    clava = {**cae, 'pel': V((0, -.39, -.27)), 'pit': 24, 'yaw': 26, 'manoD': V((-.04, -1.14, .82)), 'codoD': V((-.7, .2, -.6)), 'lanza': V((.12, -.90, -.35)), 'manoI': V((.42, 0, .66))}
    hacer('hierro', 1.7, [(0, pose(**SABLE_B)), (.18, sube_), (.36, arriba_), (.44, arriba_), (.53, pasa), (.62, cae), (.74, clava), (1.02, clava), (1.38, pose(**{**SABLE_B, 'manoD': V((-.30, -.52, .98))}, pel=V((0, -.14, -.10)), yaw=8, pieI=V((.17, -.36, .04)), talI=-8, talD=12)), (1.7, pose(**SABLE_B))])
if PERSONAJE == 'odin':  # sobre Sleipnir, con las riendas en la izquierda y Gungnir al frente. El asiento y los estribos están donde los pone sleipnir.py, y el vaivén va con las dos zancadas de galope.py
    AL_PASO = pose(boca=.3, pel=en_m(0, .06, .70), pyaw=0, ppit=-4, yaw=-8, pit=8, hyaw=6, hpit=-6, pieI=en_m(.465, -.18, .965), pieIy=14, talI=-6, pieD=en_m(-.465, -.18, .965), pieDy=-14, talD=-6,
                   manoD=en_m(-.52, -.20, 1.98), codoD=V((-.8, .7, -.3)), lanza=V((-.26, -.95, .16)), manoI=en_m(.11, -.47, 1.97), codoI=V((.8, .5, -.5)), asta=V((-.8, -.3, .5)))
    def bota(p, u): s, c = math.sin(4 * math.pi * u), math.cos(4 * math.pi * u); p['pit'] -= 5 * s; p['ppit'] -= 2 * s; p['hpit'] += 4 * s; p['pel'] = p['pel'] + V((0, 0, .012 + .012 * c)); p['manoD'] = p['manoD'] + V((0, 0, .02 * c)); p['lanza'] = p['lanza'] + V((0, 0, .04 * s))
    hacer('monta', 32 / 30, [(0, AL_PASO), (32 / 30, AL_PASO)], bota, True)
if PERSONAJE == 'eisenhower':  # asomado por la escotilla del B-17, con la derecha en el brocal y la izquierda señalando el blanco. La escotilla está donde la pone b17.py
    AL_MANDO = pose(pel=en_m(0, -.02, 0), pyaw=0, yaw=-10, pit=5, hyaw=8, hpit=4, senala=1, espalda=0, garraI=.9, garraD=.5, manoI=en_m(.22, -.62, 1.47), codoI=V((.8, .3, -.5)), asta=V((-1, -.1, .1)), dedosI=V((-.05, -1, -.06)),
                    manoD=en_m(-.31, -.24, 1.17), codoD=V((-.9, .4, -.2)), lanza=V((1, -.3, .1)), dedosD=V((-.3, -1, -.3)), pieI=en_m(.11, -.02, 0), pieD=en_m(-.11, .06, 0))
    def manda(p, u): s, c = math.sin(2 * math.pi * u), math.cos(2 * math.pi * u); p['pit'] += 2 * s; p['yaw'] += 5 * c; p['hyaw'] += 7 * s; p['manoI'] = p['manoI'] + V((.05 * c, 0, .03 * s))
    hacer('monta', 3.6, [(0, AL_MANDO), (3.6, AL_MANDO)], manda, True)
if PERSONAJE == 'thor':  # de pie en su carro, con las riendas en la izquierda y Mjölnir en alto. El piso y las riendas están donde los pone cabras.py, y el vaivén va con las dos zancadas de galope.py
    AL_TRUENO = pose(boca=.5, pel=en_m(0, .06, -.09), pyaw=-16, ppit=2, yaw=-14, pit=6, hyaw=22, hpit=-4, pieI=en_m(.15, -.20, .03), pieIy=6, pieD=en_m(-.17, .24, .03), pieDy=-40,
                     manoD=en_m(-.50, .02, 1.84), codoD=V((-.8, .5, -.3)), lanza=V((-.22, .30, .93)), manoI=en_m(.17, -.56, 1.09), codoI=V((.8, .4, -.5)), asta=V((-.8, -.3, .5)))
    def rueda(p, u): s, c = math.sin(4 * math.pi * u), math.cos(4 * math.pi * u); p['pit'] += 3 * s; p['pel'] = p['pel'] + V((0, 0, .014 * c)); p['manoD'] = p['manoD'] + V((0, .03 * math.sin(2 * math.pi * u), .03 * c)); p['hpit'] -= 3 * s
    hacer('monta', 32 / 30, [(0, AL_TRUENO), (32 / 30, AL_TRUENO)], rueda, True)
if PERSONAJE == 'wukong':  # de pie en su nube, agachado contra el viento, con el bastón a un lado y la izquierda de visera, oteando
    OTEA = pose(pel=V((0, .03, -.17)), pyaw=-34, ppit=4, yaw=8, pit=10, hyaw=22, hpit=-4, pieI=V((.20, -.34, 0)), pieIy=-4, pieD=V((-.22, .30, 0)), pieDy=-52, manoD=V((-.50, .02, 1.06)), codoD=V((-.8, .6, -.2)), lanza=V((-.30, -.62, .72)), manoI=V((.10, -.315, 1.62)), codoI=V((.95, -.1, -.1)), asta=V((.10, -1, .10)), garra=.08)
    def mece(p, u): s, c = math.sin(2 * math.pi * u), math.cos(2 * math.pi * u); p['pel'] = p['pel'] + V((.015 * c, 0, .022 * s)); p['rol'] += 2.5 * c; p['pit'] += 1.5 * s; p['hyaw'] += 7 * c; p['manoI'] = p['manoI'] + V((0, 0, .018 * s)); p['manoD'] = p['manoD'] + V((0, 0, .03 * s))
    hacer('monta', 2.4, [(0, OTEA), (2.4, OTEA)], mece, True)
if PERSONAJE == 'rostam':  # sobre el Simurgh, con la maza en alto y la izquierda en el collar. El asiento está donde lo pone simurgh.py, y el vaivén va con el aleteo de aleteo.py
    EN_AVE = pose(boca=.4, pel=en_m(0, .05, .57), pyaw=0, ppit=-2, yaw=-10, pit=12, hyaw=8, hpit=-10, pieI=en_m(.53, .02, .93), pieIy=12, talI=14, pieD=en_m(-.53, .02, .93), pieDy=-12, talD=14,
                  manoD=en_m(-.52, -.26, 1.98), codoD=V((-.9, .5, -.2)), lanza=V((-.16, -.45, .88)), manoI=en_m(.13, -.46, 1.74), codoI=V((.8, .5, -.4)), asta=V((-.8, -.3, .4)))
    def vuela(p, u): s = math.sin(2 * math.pi * u); p['pit'] += 3 * s; p['hpit'] -= 3 * s; p['pel'] = p['pel'] + V((0, 0, .012 * s)); p['manoD'] = p['manoD'] + V((0, 0, .035 * math.sin(2 * math.pi * u - .8)))
    hacer('monta', 1.6, [(0, EN_AVE), (1.6, EN_AVE)], vuela, True)
if PERSONAJE == 'abderraman':  # sentado en el planeador de Ibn Firnás, con la palanca en la izquierda y el cetro señalando a su presa. El asiento está donde lo pone planeador.py
    EN_ALAS = pose(calza=1, pel=en_m(0, .10, -.46), pyaw=0, ppit=-4, yaw=-6, pit=4, hyaw=4, hpit=2, pieI=en_m(.12, -.52, .06), pieIy=6, pieD=en_m(-.12, -.52, .06), pieDy=-6,
                   manoD=en_m(-.40, -.34, 1.16), codoD=V((-.9, .4, -.4)), lanza=V((-.14, -.55, .82)), manoI=en_m(.16, -.42, .80), codoI=V((.9, .3, -.3)), asta=V((-.2, -.3, 1)))
    def planea(p, u): s, c = math.sin(2 * math.pi * u), math.cos(2 * math.pi * u); p['rol'] += 3 * s; p['hyaw'] += 9 * c; p['pit'] += 1.5 * c; p['manoD'] = p['manoD'] + V((0, 0, .025 * s))
    hacer('monta', 3.2, [(0, EN_ALAS), (3.2, EN_ALAS)], planea, True)
if PERSONAJE == 'baronrojo': hacer('baronrojo', 1.25, gafas(0)); hacer('pilota', 2.5, pilota()); hacer('aterriza', 1.25, gafas(1))

if SOLDADO or PERSONAJE in ('arcabucero', 'granadero'):
    for a in [a for a in bpy.data.actions if a.name not in (('reposo', 'carrera', 'leonidas') if SOLDADO else ('reposo', 'marcha', PERSONAJE))]: bpy.data.actions.remove(a)
rig.animation_data.action = bpy.data.actions['reposo']; sc.frame_set(0)
for o in [o for o in bpy.data.objects if o.name.startswith('_v')]: bpy.data.objects.remove(o)
for o in bpy.data.objects: print(o.name, o.type, len(o.data.vertices) if o.type == 'MESH' else '')
for im in [i for i in bpy.data.images if '_orm' in i.name]:  # donde una prenda rozaba a otra, la sombra horneada dejaba manchas negras: nunca baja del 45 %
    px = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(px); px[0::4] = np.maximum(px[0::4], .45); im.pixels.foreach_set(px); im.update(); im.pack()
bpy.ops.export_scene.gltf(filepath=OBRA + '/crudo.glb', export_format='GLB', export_image_format='WEBP', export_image_quality=82, export_animation_mode='ACTIONS',
    export_yup=True, export_skins=True, export_morph=False, export_def_bones=False, export_all_influences=False, export_optimize_animation_size=True, export_vertex_color='MATERIAL', export_extras=False)
# Blender escribe pistas fijas también para los huesos que mueve el juego: fuera, que con la cabellera de Medusa ocupaban medio mega
crudo = open(OBRA + '/crudo.glb', 'rb').read(); n = int.from_bytes(crudo[12:16], 'little'); j = json.loads(crudo[20:20 + n])
for a in j['animations']:
    a['channels'] = [c for c in a['channels'] if a['name'] == 'monta' or not j['nodes'][c['target']['node']]['name'].startswith(DEL_JUEGO)]
    usados = sorted({c['sampler'] for c in a['channels']}); a['samplers'] = [a['samplers'][i] for i in usados]
    for c in a['channels']: c['sampler'] = usados.index(c['sampler'])
t = json.dumps(j).encode(); t += b' ' * (-len(t) % 4); resto = crudo[20 + n:]
open(OBRA + '/crudo.glb', 'wb').write(crudo[:8] + (20 + len(t) + len(resto)).to_bytes(4, 'little') + len(t).to_bytes(4, 'little') + crudo[16:20] + t + resto)
