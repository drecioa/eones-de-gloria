# Anima el esqueleto con poses clave y cinemática inversa, y exporta el modelo para la web.
from taller import PERSONAJE, OBRA
import bpy, math
from mathutils import Vector as V, Matrix, Quaternion as Q
bpy.ops.wm.open_mainfile(filepath=OBRA + '/horneado.blend')
sc = bpy.context.scene; sc.render.fps = 30; rig = bpy.data.objects['Esqueleto']
for o in [o for o in bpy.data.objects if o.name.startswith('_v')]: bpy.data.objects.remove(o)
# Huesos nuevos sin deformar el cuerpo: la punta de cada arma, de donde salen estelas y disparos, y el martillo de Thor, que se oculta al lanzarlo.
PUNTA = dict(aquiles=(1.40, 0), juana=(.90, 1.40), thor=(.36, 0), anubis=(.87, 0), samurai=(.82, 0), cleopatra=(.36, .535), jaguar=(.72, 0), merlin=(.72, 0), medusa=(0, 0), gengis=(0, 0))[PERSONAJE]
def empuñadura(l):
    h = lambda n: rig.matrix_world @ rig.data.bones[f'{n}_{l}'].head_local
    m = h('hand'); dr = (h('middle_01') - m).normalized(); idx = (h('index_01') - h('pinky_01')).normalized(); palma = dr.cross(idx).normalized(); palma = -palma if palma.z > 0 else palma
    return m.lerp(h('middle_01'), .85) + palma * .034, (idx - dr * idx.dot(dr) * .6).normalized()
NUEVOS = {f'punta_{l}': (f'hand_{l}', (e := empuñadura(l))[0] + e[1] * z, e[1]) for l, z in zip('rl', PUNTA)}
if PERSONAJE == 'thor':
    NUEVOS['arma'] = ('hand_r', *empuñadura('r')); bpy.data.objects['Armadura'].vertex_groups['hand_r'].name = 'arma'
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
rot = lambda ej, g: Matrix.Rotation(math.radians(g), 3, ej)
def marco(d, p):
    d = d.normalized(); p = (p - d * p.dot(d)).normalized(); return Matrix((d, p, d.cross(p))).transposed()
# ejes de las manos y del escudo en reposo (los mismos que usa sastre.py)
def agarre(l):
    m = H['hand_' + l]; dr = (H['middle_01_' + l] - m).normalized(); idx = (H['index_01_' + l] - H['pinky_01_' + l]).normalized()
    palma = dr.cross(idx).normalized(); palma = -palma if palma.z > 0 else palma
    return dr, (idx - dr * idx.dot(dr) * .6).normalized(), m.lerp(H['middle_01_' + l], .85) + palma * .034 - m
DR, ARMA0, PUNO = {}, {}, {}
for l in 'lr': DR[l], ARMA0[l], PUNO[l] = agarre(l)
da = (H['hand_l'] - H['lowerarm_l']).normalized(); esc0 = V((.8, 0, .6)); esc0 = (esc0 - da * esc0.dot(da)).normalized()

BASE = dict(pel=V((0, .02, -.035)), pyaw=-14, ppit=2, prol=0, yaw=10, pit=0, rol=0, hyaw=8, hpit=2,
            manoD=V((-.44, -.10, 1.20)), codoD=V((-.6, .8, -.3)), lanza=V((.03, -.10, 1)),
            manoI=V((.40, -.27, 1.14)), codoI=V((.8, .6, -.4)), escudo=V((.62, -.78, .08)),
            pieI=V((.150, -.17, 0)), pieIy=10, talI=0, pieD=V((-.165, .15, 0)), pieDy=-42, talD=0, capa=0, garra=1, alto=0, giro=0, tumba=0)
def pose(**k): p = dict(BASE); p.update(k); return p
def inter(ps, t):
    for (a, A), (b, B_) in zip(ps, ps[1:]):
        if t <= b:
            u = (t - a) / (b - a); u = u * u * (3 - 2 * u)
            return {k: (A[k].lerp(B_[k], u) if isinstance(A[k], V) else None if A[k] is None else A[k] + (B_[k] - A[k]) * u) for k in A}
    return dict(ps[-1][1])

def resolver(p, capas):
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
        fk(n)
        if n == 'pelvis': M[n].translation = M[n].translation + p['pel']; gira(n, Rp)
        elif n.startswith('spine'): gira(n, qp.slerp(qc, int(n[-1]) / 3).to_matrix())
        elif n in ('neck_01', 'head'):
            R = rot('Z', p['hyaw']) @ rot('X', p['hpit']); gira(n, qc.slerp(R.to_quaternion(), .5 if n == 'neck_01' else 1).to_matrix())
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
            m = p['mano' + L_]
            arma = p['lanza'] if l == 'r' else p.get('asta')
            if arma:  # la mano gira para que el arma apunte donde toca y cierre alrededor de ella
                d = arma.normalized(); an = (m - M['upperarm_' + l].translation); an = (an - d * an.dot(d)).normalized()
                M['_mano' + l] = marco(d, an) @ marco(ARMA0[l], DR[l]).transposed(); m = m - M['_mano' + l] @ PUNO[l]
            dos('upperarm_' + l, n, m, p['codo' + L_], polo0, 'hand_' + l)
            if l == 'l' and not arma and p['escudo']:
                e = (M[n].to_3x3() @ REST[n].to_3x3().transposed()); d = (e @ da).normalized(); w = p['escudo'] - d * p['escudo'].dot(d)
                M[n] = Matrix.Translation(M[n].translation) @ (marco(d, w) @ marco(da, esc0).transposed() @ REST[n].to_3x3()).to_4x4()
        elif n.startswith('hand') and '_mano' + n[-1] in M: gira(n, M['_mano' + n[-1]])
        elif n.split('_')[0] in ('index', 'middle', 'ring', 'pinky', 'thumb'):  # puños cerrados
            l = n[-1]; j = int(n.split('_')[1]); f = n.split('_')[0]
            hd = (H['middle_01_' + l] - H['hand_' + l]).normalized(); ej = (H['index_01_' + l] - H['pinky_01_' + l]).normalized(); pal = hd.cross(ej); pal = -pal if pal.z > 0 else pal
            if f == 'thumb': g = (12, 28, 30)[j - 1]; ej = hd
            else: g = {'r': (62, 78, 45), 'l': (50, 70, 40)}[l][j - 1] * (p['garra'] if not (p['lanza'] if l == 'r' else p.get('asta')) and not (l == 'l' and p['escudo']) else 1)
            u = (T[n] - H[n]).normalized(); obj = pal if f != 'thumb' else (H['pinky_01_' + l] - H['index_01_' + l]).normalized() * .3 + pal
            eje = u.cross(obj).normalized(); pa = B[n].parent.name
            RM = M[pa].to_3x3() @ REST[pa].to_3x3().transposed()
            M[n] = Matrix.Translation(M[n].translation) @ (RM @ Matrix.Rotation(math.radians(g), 3, eje) @ REST[n].to_3x3()).to_4x4()
        elif n.startswith('bandera'):  # el paño vuela hacia atrás y ondea alrededor del asta
            k = int(n[-1]); eje0, vuelo0 = V(sc['bandera'][3:6]), V(sc['bandera'][6:]); d = p['asta'].normalized()
            onda = Matrix.Rotation(math.radians(p['viento'] + (9 + 7 * k) * math.sin(p['fase'] - 1.1 * k)), 3, d)
            M[n] = Matrix.Translation(M[n].translation) @ (marco(d, onda @ V((0, 1, 0))) @ marco(eje0, vuelo0).transposed() @ REST[n].to_3x3()).to_4x4()
        elif n.startswith('capa'): gira(n, rot('Z', p['pyaw'] + p['yaw'] * .5) @ rot('X', capas[int(n[-1]) - 1]))
    return M

TALLA = H['upperarm_l'].z / 1.526
def hacer(nombre, dur, ps, extra=None, bucle=False):
    act = bpy.data.actions.new(nombre); act.use_fake_user = True
    rig.animation_data_create(); rig.animation_data.action = act
    n = round(dur * 30); cap = [0.] * 4; vel = [0.] * 4; ant = ant_z = None; muestras = []
    vueltas = 3 if bucle else 1
    for i in range(-20, n * vueltas + 1):
        t = max(0, i) / 30; t = t % dur if bucle and i < n * vueltas else min(t, dur) if not bucle else 0.
        p = inter(ps, t)
        p['fase'] = 2 * math.pi * (t / dur) * max(1, round(dur / .9))  # ondas enteras: el bucle no salta
        if extra: extra(p, t / dur)
        if PERSONAJE in ESTILOS:  # posturas escritas a la talla de Aquiles
            for k in ('pel', 'manoD', 'manoI', 'pieD', 'pieI'): p[k] = p[k] * TALLA
            if PERSONAJE == 'samurai': p['asta'] = p['lanza']; p['manoI'] = p['manoD'] - p['lanza'].normalized() * .135
        for k in ('pel', 'manoD', 'manoI', 'pieD', 'pieI'): p[k] = rot('Z', p['giro']) @ (p[k] + V((0, 0, p['alto'])))
        for k in ('codoD', 'codoI', 'lanza', 'escudo', 'asta'): p[k] = p.get(k) and rot('Z', p['giro']) @ p[k]
        for k in ('pyaw', 'hyaw', 'pieDy', 'pieIy'): p[k] += p['giro']
        R = (rot('Z', -p['giro']) @ p['pel']).y; v = 0 if ant is None else (R - ant) * 30; ant = R; vz = 0 if ant_z is None else max(-4, min(4, (p['pel'].z - ant_z) * 30)); ant_z = p['pel'].z
        for k in range(4):  # la capa cae por su peso y se retrasa cuando el cuerpo se mueve
            meta = 5 + 1.5 * k + p['capa'] * (1 + .2 * k) - (vz * 14 * (1 + .3 * k) if not bucle else 0) + max(-6, min(60, -v * 34 * (1 + .25 * k))); ref = meta if k == 0 else meta * .5 + cap[k - 1] * .5
            vel[k] += ((ref - cap[k]) * 90 - vel[k] * 11) / 30; cap[k] = max(1.5, cap[k] + vel[k] / 30)
        if i >= n * (vueltas - 1): muestras.append((i - n * (vueltas - 1), p, list(cap)))
    if bucle: muestras[-1] = (n, muestras[0][1], muestras[0][2])
    previo = {}
    for i, p, c in muestras:
        if i % 2 and i != n: continue
        M = resolver(p, c)
        for b in ORDEN:
            pb = rig.pose.bones[b]; pa = B[b].parent
            loc = (REST[pa.name].inverted() @ REST[b]).inverted() @ (M[pa.name].inverted() @ M[b]) if pa else REST[b].inverted() @ M[b]
            l, q, _ = loc.decompose()
            if b in previo: q.make_compatible(previo[b])
            previo[b] = q.copy(); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=i)
            if b == 'pelvis': pb.location = l; pb.keyframe_insert('location', frame=i)
    return act

def respira(p, u):
    s = math.sin(u * 2 * math.pi); s2 = math.sin(u * 2 * math.pi - .7)
    p['pel'] = p['pel'] + V((.010 * math.sin(u * 2 * math.pi + .5), 0, .005 * s)); p['pit'] += -1.6 * s; p['manoI'] = p['manoI'] + V((0, 0, .010 * s2))
    p['rol'] += .8 * math.sin(u * 2 * math.pi + .5); p['hyaw'] += 5 * math.sin(u * 2 * math.pi + 1.2); p['hpit'] += 1.2 * s2; p['capa'] += 2.5 * math.sin(u * 2 * math.pi)
# --- posturas de cada personaje: base, armado del golpe, impacto y remate; lo que no se dice queda como en la base
LIBRE = dict(escudo=None, manoI=V((.40, -.06, 1.06)), codoI=V((.8, .7, -.1)))
TAJO = dict(base=dict(manoD=V((-.36, -.32, 1.12)), codoD=V((-.8, .6, -.2)), lanza=V((.14, -.70, .66)), **LIBRE),
            alza=dict(manoD=V((-.28, .02, 1.86)), codoD=V((-.9, .2, .1)), lanza=V((.10, .80, .60)), manoI=V((.40, -.34, 1.26))),
            golpe=dict(manoD=V((-.04, -.98, 1.26)), codoD=V((-1, .1, -.2)), lanza=V((.10, -.98, -.16)), manoI=V((.46, .02, 1.12))),
            hunde=dict(manoD=V((.02, -.98, 1.04)), lanza=V((.20, -.86, -.48))), carrera=dict(manoD=V((-.42, -.02, 1.10)), lanza=V((-.10, -.80, .58)), manoI=V((.36, -.20, 1.14))))
CONJURO = dict(alza=dict(pel=V((0, .06, -.04)), pit=-6, manoD=V((-.36, -.12, 1.58)), lanza=V((-.06, .22, 1)), manoI=V((.40, -.30, 1.40))),
               golpe=dict(pel=V((0, -.14, -.07)), pyaw=6, ppit=5, yaw=16, pit=6, manoD=V((-.20, -.66, 1.42)), lanza=V((.04, -.62, .78)), manoI=V((.28, -.62, 1.36)), pieI=V((.14, -.36, 0)), talD=12),
               hunde=dict(manoD=V((-.20, -.68, 1.40))))
def con(e, **k): return {f: {**e.get(f, {}), **k.get(f, {})} for f in {*e, *k}}
ESTILOS = {
    'thor': con(TAJO, base=dict(manoD=V((-.44, -.20, 1.08)), lanza=V((-.05, -.66, .60)))),
    'anubis': con(TAJO, base=dict(manoD=V((-.46, -.26, 1.18)), lanza=V((.02, -.05, 1))), carrera=dict(lanza=V((-.05, -.90, .40)))),
    'samurai': con(TAJO, base=dict(manoD=V((-.08, -.42, 1.18)), codoD=V((-.9, .3, -.5)), codoI=V((.9, .3, -.5)), lanza=V((.04, -.72, .70)), escudo=None),
                   alza=dict(manoD=V((-.06, -.16, 1.80)), lanza=V((.02, .62, .78))), golpe=dict(manoD=V((-.03, -.88, 1.24)), lanza=V((.03, -.99, -.06))), hunde=dict(manoD=V((-.01, -.86, 1.04)), lanza=V((.05, -.90, -.42))), carrera=dict(manoD=V((-.24, -.26, 1.12)), lanza=V((.10, -.60, .78)))),
    'cleopatra': con(TAJO, base=dict(manoD=V((-.34, -.28, 1.14)), lanza=V((.20, -.80, .50)), manoI=V((.42, -.16, 1.16)), asta=V((.04, -.02, 1))),
                     alza=dict(manoD=V((-.34, .08, 1.56)), lanza=V((.05, -.80, .55))), golpe=dict(manoD=V((-.06, -1.0, 1.32)), lanza=V((.05, -1, .05)), manoI=V((.46, -.22, 1.14)), asta=V((.08, .16, 1))), hunde=dict(manoD=V((-.04, -1.04, 1.28)), lanza=V((.05, -1, -.05))), carrera=dict(manoI=V((.38, -.22, 1.20)), asta=V((.05, .25, 1)))),
    'jaguar': con(TAJO, base=dict(escudo=V((.62, -.78, .08)), manoI=V((.40, -.27, 1.14)), codoI=V((.8, .6, -.4))), alza=dict(manoI=V((.20, -.42, 1.28)), escudo=V((.25, -.95, .10))), golpe=dict(manoI=V((.46, -.42, 1.02)), escudo=V((.85, -.5, .1))), carrera=dict(manoI=V((.32, -.36, 1.20)), escudo=V((.45, -.88, .08)))),
    'merlin': con(CONJURO, base=dict(manoD=V((-.44, -.28, 1.18)), lanza=V((.02, -.04, 1)), **LIBRE, garra=.35)),
    'medusa': con(CONJURO, base=dict(lanza=None, escudo=None, garra=.42, manoD=V((-.46, -.30, 1.20)), manoI=V((.44, -.36, 1.34)), codoD=V((-.8, .5, -.5)), codoI=V((.8, .5, -.5)), hpit=6),
                  alza=dict(lanza=None, manoD=V((-.56, -.02, 1.58)), manoI=V((.56, -.02, 1.62)), pit=-10, hpit=-8), golpe=dict(lanza=None, manoD=V((-.30, -.68, 1.40)), manoI=V((.30, -.70, 1.46)), pit=12, hpit=10), hunde=dict(lanza=None, manoD=V((-.32, -.70, 1.36)))),
    # tensa el arco de perfil y suelta la flecha en el golpe
    'gengis': dict(base=dict(lanza=None, escudo=None, garra=.6, manoD=V((-.36, -.12, 1.06)), codoD=V((-.7, .7, -.1)), manoI=V((.36, -.36, 1.14)), codoI=V((.8, .6, -.4)), asta=V((.30, -.25, 1))),
                   alza=dict(pel=V((0, .03, -.05)), pyaw=-38, yaw=-24, hyaw=4, manoI=V((.06, -.74, 1.54)), asta=V((.10, 0, 1)), manoD=V((-.10, .02, 1.56)), codoD=V((-.7, .8, .15)), garra=1, pieI=V((.10, -.26, 0)), pieD=V((-.13, .20, 0))),
                   golpe=dict(pel=V((0, .02, -.05)), pyaw=-38, yaw=-28, hyaw=4, manoI=V((.06, -.76, 1.54)), asta=V((.10, -.06, 1)), manoD=V((-.24, .24, 1.54)), codoD=V((-.7, .8, .1)), garra=.3, pieI=V((.10, -.26, 0)), pieD=V((-.13, .20, 0))), hunde={}),
}
E_ = ESTILOS.get(PERSONAJE)
if E_: BASE.update(E_['base'], viento=0)
if PERSONAJE == 'juana':
    BASE.update(pel=V((0, .02, -.03)), pyaw=-12, yaw=6, hyaw=8, manoD=V((-.30, -.31, 1.02)), codoD=V((-.8, .6, -.2)), lanza=V((.16, -.74, .62)),
                manoI=V((.40, -.10, 1.17)), codoI=V((.8, .7, -.3)), asta=V((.05, .06, 1)), viento=0,
                pieI=V((.135, -.16, 0)), pieD=V((-.15, .13, 0)))
BAJA = pose()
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
    vuelve = pose(pel=V((0, -.10, -.08)), yaw=8, pit=3, pieI=V((.145, -.38, .05)), talI=-8, talD=12) if melé else BAJA
else:  # tajo de arriba abajo con la espada, con el estandarte en alto
    alza = pose(pel=V((0, .08, -.07)), pyaw=-28, yaw=-12, pit=-6, rol=-4, hyaw=2, hpit=4, manoD=V((-.24, .02, 1.70)), codoD=V((-.9, .2, .1)), lanza=V((.10, .80, .60)),
                manoI=V((.40, -.20, 1.20)), asta=V((.10, -.04, 1)), pieI=V((.135, -.22, .05)), talI=-14)
    golpe = pose(pel=V((0, -.38, -.19)), pyaw=10, ppit=8, yaw=24, pit=16, hyaw=0, hpit=2, manoD=V((-.02, -.96, 1.12)), codoD=V((-1, .1, -.2)), lanza=V((.12, -.98, -.22)),
                 manoI=V((.46, -.26, 1.14)), asta=V((.12, .22, 1)), viento=10, pieI=V((.12, -.64, 0)), pieIy=4, talD=34)
    hunde = dict(golpe); hunde.update(pel=V((0, -.40, -.205)), manoD=V((.04, -.94, .92)), lanza=V((.22, -.86, -.48)))
    vuelve = pose(pel=V((0, -.12, -.09)), pyaw=-6, yaw=8, pit=3, manoD=V((-.28, -.46, 1.04)), lanza=V((.10, -.85, .40)), pieI=V((.135, -.38, .05)), talI=-8, talD=12)
hacer('reposo', 4., [(0, BAJA), (4., BAJA)], respira, True)
def corre(p, u):
    a = 2 * math.pi * u; c, s = math.cos(a), math.sin(a); m = lambda x: max(0, x)
    for l, k, x in (('I', 1, .10), ('D', -1, -.10)):  # cada pie se apoya delante, va hacia atrás y vuelve por el aire
        p['pie' + l] = V((x, -.44 * k * c - .06, .30 * m(-math.sin(a + (0 if k > 0 else math.pi) - .35)))); p[f'pie{l}y'] = 0
        p['tal' + l] = 62 * m(math.cos(a + (0 if k > 0 else math.pi) - math.pi - .5))
    p.update(pel=V((0, 0, -.075 - .03 * math.cos(2 * a - .6))), pyaw=9 * c, ppit=13, yaw=-18 * c, pit=5, hyaw=0, hpit=4, capa=42,
             manoD=V((-.42, .02 + .13 * c, 1.12)), lanza=V((.04, -1, .16)), manoI=V((.32, -.36 + .06 * c, 1.20)), escudo=V((.45, -.88, .08)))
    if PERSONAJE == 'juana': p.update(manoD=V((-.38, -.04 + .12 * c, 1.00)), lanza=V((-.10, -.92, .30)), manoI=V((.36, -.20 + .04 * c, 1.20)), asta=V((.05, .30, 1)))
    if E_: p.update(escudo=BASE['escudo'], lanza=BASE['lanza'], **{k: BASE[k] for k in ('manoD', 'manoI')} if 'carrera' not in E_ else {}); p.update(E_.get('carrera', {}))
hacer('carrera', .56, [(0, BAJA), (.56, BAJA)], corre, True)
hacer('ataque', 1.6, [(0, BAJA), (.42, alza), (.52, alza), (.70, golpe), (.92, hunde), (1.25, vuelve), (1.6, BAJA)])
if PERSONAJE == 'aquiles':
    herido = pose(pel=V((-.02, .15, -.08)), pyaw=-26, ppit=-6, yaw=-14, pit=-13, rol=6, hyaw=-18, hpit=-12, manoD=V((-.56, .08, 1.24)), lanza=V((-.22, .10, 1)), manoI=V((.42, -.20, 1.32)), escudo=V((.5, -.85, .2)), talI=-10, pieI=V((.15, -.17, 0)))
    encoge = pose(pel=V((0, .08, -.10)), pyaw=-20, yaw=2, pit=12, hpit=12, manoI=V((.28, -.36, 1.24)), escudo=V((.35, -.93, .1)))
elif E_:
    herido = pose(pel=V((-.02, .15, -.07)), pyaw=-24, ppit=-6, yaw=-14, pit=-13, rol=6, hyaw=-18, hpit=-12, talI=-10, manoD=BASE['manoD'] + V((-.10, .16, .06)), manoI=BASE['manoI'] + V((.04, .10, .08)))
    encoge = pose(pel=V((0, .08, -.09)), pyaw=-18, yaw=2, pit=12, hpit=12)
else:
    herido = pose(pel=V((-.02, .14, -.07)), pyaw=-24, ppit=-6, yaw=-14, pit=-13, rol=6, hyaw=-18, hpit=-12, manoD=V((-.44, -.06, 1.06)), lanza=V((-.30, -.60, .75)), manoI=V((.40, .02, 1.17)), asta=V((-.06, .22, 1)), talI=-10)
    encoge = pose(pel=V((0, .07, -.09)), pyaw=-18, yaw=2, pit=12, hpit=12, manoD=V((-.24, -.34, 1.08)), lanza=V((.45, -.50, .74)))
hacer('golpe', .9, [(0, BAJA), (.13, herido), (.26, herido), (.52, encoge), (.9, BAJA)])

# --- lo común a los diez: aturdido, derrota y victoria
def aturde(p, u):
    a = 2 * math.pi * u; c, d = math.cos(a), math.sin(a)
    p.update(pel=p['pel'] + V((.035 * d, 0, -.05)), pit=p['pit'] + 16 + 3 * c, rol=7 * d, hyaw=14 * c, hpit=26 + 6 * math.sin(2 * a), prol=2 * d)
    for k, x in (('manoD', -.36), ('manoI', .34)):
        if not (k == 'manoI' and (p['escudo'] or p.get('asta'))): p[k] = V((x, -.16 + .03 * c, 1.0 + .015 * d))
hacer('aturdido', 2., [(0, BAJA), (2., BAJA)], aturde, True)
ROD = dict(pel=V((0, -.02, -.46)), pit=14, hpit=20, pieD=V((-.15, .42, .02)), pieI=V((.15, .40, .02)), pieDy=-6, pieIy=6, talD=72, talI=72, manoD=V((-.40, -.18, .72)), manoI=V((.38, -.18, .72)))
PLANO = dict(escudo=V((.3, -.1, 1)) if BASE['escudo'] else None, lanza=V((.35, -.94, .02)) if BASE['lanza'] else None, **({'asta': V((-.10, -.98, .10))} if BASE.get('asta') else {}))
SUELO = {**ROD, **PLANO, **dict(pel=V((0, 0, -.83)), pyaw=0, yaw=0, ppit=84, pit=2, hyaw=-34, hpit=78, tumba=1.4, pieD=V((-.16, .84, .02)), pieI=V((.17, .84, .02)), pieDy=-14, pieIy=14, talD=82, talI=82,
                                manoD=V((-.46, -.62, .055)), manoI=V((.44, -.56, .055)), codoD=V((-1, .2, .3)), codoI=V((1, .2, .3)), capa=60)}
hacer('derrota', 1.6, [(0, BAJA), (.16, herido), (.30, herido), (.68, pose(**ROD)), (.80, pose(**ROD)), (1.18, pose(**SUELO)), (1.6, pose(**SUELO))])
arr = lambda **k: pose(**{**dict(pel=V((0, 0, -.01)), pyaw=-10, yaw=2, pit=-9, hyaw=0, hpit=-14, manoD=V((-.36, -.12, 2.02)), codoD=V((-1, .1, -.3)), lanza=BASE['lanza'] and V((-.10, -.12, 1))), **k})
FESTEJO = dict(aquiles=dict(manoI=V((.58, -.22, 1.30)), codoI=V((.7, .7, -.5)), escudo=V((.75, -.6, .25))), jaguar=dict(manoI=V((.58, -.22, 1.34)), codoI=V((.7, .7, -.5)), escudo=V((.75, -.6, .25))),
               juana=dict(manoI=V((.34, -.22, 1.72)), asta=V((.05, .02, 1)), viento=12), samurai=dict(manoD=V((-.20, -.14, 2.04)), lanza=V((.10, .05, 1))), medusa=dict(manoI=V((.40, -.12, 1.98)), codoI=V((1, .1, -.3))),
               gengis=dict(manoD=V((-.42, -.05, 1.02)), codoD=BASE['codoD'], manoI=V((.36, -.14, 1.98)), codoI=V((1, .1, -.3)), asta=V((.12, -.1, 1))))
arriba = arr(**FESTEJO.get(PERSONAJE, {})); abajo = dict(arriba); abajo.update(pel=V((0, .02, -.05)), pit=-3, hpit=-6, **{k: arriba[k] - V((0, .02, .20)) for k in ('manoD', 'manoI')})
hacer('victoria', 2.4, [(0, BAJA), (.40, arriba), (.72, abajo), (1.02, arriba), (1.34, abajo), (1.66, arriba), (1.95, arriba), (2.4, BAJA)])

# --- habilidades especiales: el nombre de la animación es el id de la habilidad en src/reglas/heroes.ts. El momento del impacto está en main.ts
FONDO = dict(pel=V((0, -.40, -.21)), pyaw=8, ppit=10, yaw=22, pit=14, hyaw=2, hpit=6, pieI=V((.13, -.68, 0)), pieIy=4, talD=34)  # zancada larga
HABILIDADES = {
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
    'juana1': ('juana', 2.6, lambda: [(0, BAJA), *[(t, pose(pel=V((0, 0, -.44)), pit=-4, hyaw=0, hpit=h, yaw=4, pieI=V((.15, -.34, 0)), pieD=V((-.15, .42, .02)), talD=66, manoD=V((-.20, -.34, z)), codoD=V((-.9, .2, -.4)), lanza=V((.02, -.08, 1)), manoI=V((.42, -.20, .86)), asta=V((.04, -.02, 1)), viento=v))
        for t, h, z, v in ((.55, 14, 1.10, 0), (.95, -26, 1.62, 10), (1.80, -28, 1.66, -10))], (2.6, BAJA)]),
    # adelanta el cetro y suelta el áspid
    'cleopatra': ('cleopatra', 2., lambda: [(0, BAJA), (.42, pose(pel=V((0, .06, -.05)), yaw=26, pit=-6, manoI=V((.34, .02, 1.42)), asta=V((.20, .30, 1)), manoD=V((-.40, -.36, 1.26)))),
        (.80, pose(pel=V((0, -.20, -.10)), pyaw=-24, yaw=-18, pit=10, hyaw=0, hpit=8, pieI=V((.14, -.44, 0)), talD=16, manoI=V((.10, -.74, 1.36)), codoI=V((.8, .5, -.3)), asta=V((.02, -.78, .62)), manoD=V((-.48, .10, 1.22)))),
        (1.30, pose(pel=V((0, -.21, -.10)), pyaw=-24, yaw=-18, pit=10, hyaw=0, hpit=8, pieI=V((.14, -.44, 0)), talD=16, manoI=V((.10, -.76, 1.33)), codoI=V((.8, .5, -.3)), asta=V((.02, -.82, .56)), manoD=V((-.48, .10, 1.20)))), (2., BAJA)]),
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
    # se yergue y clava la mirada
    'medusa': ('medusa', 2.4, lambda: [(0, BAJA), (.50, pose(pel=V((0, .10, .0)), pit=-12, hpit=22, hyaw=0, manoD=V((-.62, .02, 1.30)), manoI=V((.62, .02, 1.30)))),
        *[(t, pose(pel=V((0, -.20, -.08)), pyaw=0, yaw=0, pit=16, hyaw=0, hpit=h, pieI=V((.14, -.40, 0)), talD=16, manoD=V((-.70, -.20, 1.62)), codoD=V((-.6, .6, -.5)), manoI=V((.70, -.20, 1.62)), codoI=V((.6, .6, -.5)))) for t, h in ((.82, -2), (1.55, 0))], (2.4, BAJA)]),
    # apunta al cielo y suelta: la lluvia de flechas la dibuja main.ts
    'gengis': ('gengis', 2.2, lambda: [(0, BAJA), *[(t, pose(**{**E_['alza'], 'pit': -16, 'hpit': -26, 'manoI': V((.06, -.58, 1.86)), 'asta': V((.10, .55, .84)), 'manoD': V((-.12, .14 * k - .06, 1.52 - .06 * k)), 'garra': 1})) for t, k in ((.45, 0), (.78, 1))],
        (.88, pose(**{**E_['golpe'], 'pit': -16, 'hpit': -26, 'manoI': V((.06, -.60, 1.88)), 'asta': V((.10, .50, .86)), 'manoD': V((-.26, .26, 1.42))})), (1.45, pose(**{**E_['golpe'], 'pit': -14, 'hpit': -24, 'manoI': V((.06, -.60, 1.84)), 'asta': V((.10, .45, .88)), 'manoD': V((-.28, .24, 1.38))})), (2.2, BAJA)]),
    # levanta el corazón del rival para pesarlo
    'anubis': ('anubis', 2.4, lambda: [(0, BAJA), (.45, pose(pel=V((0, .06, -.03)), pit=-8, hyaw=0, hpit=-6, manoD=V((-.46, -.16, 1.52)), lanza=V((-.08, .10, 1)), manoI=V((.36, -.30, 1.10)))),
        (.85, pose(pel=V((0, -.18, -.09)), pit=8, hyaw=0, hpit=6, pieI=V((.14, -.42, 0)), talD=14, manoD=V((-.42, -.40, 1.22)), lanza=V((0, -.16, 1)), manoI=V((.20, -.74, 1.16)), codoI=V((.8, .5, -.4)))),
        *[(t, pose(pel=V((0, -.16, -.05)), pit=-2, hyaw=0, hpit=-10, pieI=V((.14, -.42, 0)), talD=12, manoD=V((-.42, -.40, 1.26)), lanza=V((0, -.12, 1)), manoI=V((.22, -.66, z)), codoI=V((.8, .5, -.4)))) for t, z in ((1.30, 1.62), (1.60, 1.64))], (2.4, BAJA)]),
}
for n, (quien, dur, ps) in HABILIDADES.items():
    if quien == PERSONAJE: hacer(n, dur, ps())

rig.animation_data.action = bpy.data.actions['reposo']; sc.frame_set(0)
for o in [o for o in bpy.data.objects if o.name.startswith('_v')]: bpy.data.objects.remove(o)
for o in bpy.data.objects: print(o.name, o.type, len(o.data.vertices) if o.type == 'MESH' else '')
bpy.ops.export_scene.gltf(filepath=OBRA + '/crudo.glb', export_format='GLB', export_image_format='WEBP', export_image_quality=82, export_animation_mode='ACTIONS',
    export_yup=True, export_skins=True, export_morph=False, export_def_bones=False, export_all_influences=False, export_optimize_animation_size=True, export_vertex_color='MATERIAL', export_extras=False)
