# Las dos serpientes sueltas: el áspid que llama Cleopatra y la víbora que lanza Medusa. Cada una es un tubo recto con un hueso cada poco, que el juego dobla por el camino que quiera (src/batalla/serpientes.ts).
# Mira hacia -y, con el lomo hacia arriba y la punta de la cola en el origen. La boca se abre con el hueso «mandibula» y la capucha del áspid, con la forma «capucha».
from taller import PERSONAJE, OBRA
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector as V
ASPID = PERSONAJE == 'aspid'; pi = math.pi
paso = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def tramos(ps, x): return np.interp(x, [p[0] for p in ps], [p[1] for p in ps])
def suaves(ps, x): return sum(tramos(ps, x + d) for d in (-.03, -.015, 0, .015, .03)) / 5

# --- medidas, en metros. En la cabeza, h va de 0 (nuca) a 1 (morro)
if ASPID:
    LARGO, CAB, BISAGRA = 2.5, .185, .30
    GORDO = ((0, .003), (.04, .013), (.15, .030), (.35, .050), (.55, .056), (.75, .053), (.92, .043), (1, .040))
    ANCHO = ((0, .041), (.2, .050), (.45, .054), (.65, .049), (.82, .040), (1, .034)); SUBE = ((0, .040), (.3, .048), (.55, .049), (.75, .042), (1, .031)); HUNDE = ((0, .038), (.25, .040), (.5, .036), (.8, .025), (1, .018))
    OJO, COLMILLO = (.66, .62, .0140), (.80, .030, .0050)  # h, rumbo desde el labio y radio; h, largo y grosor
else:
    LARGO, CAB, BISAGRA = 1.55, .25, .22
    GORDO = ((0, .003), (.05, .014), (.2, .036), (.4, .054), (.6, .062), (.8, .056), (.95, .044), (1, .044))
    ANCHO = ((0, .044), (.12, .058), (.32, .081), (.5, .077), (.7, .061), (.86, .050), (1, .045)); SUBE = ((0, .044), (.3, .063), (.55, .065), (.75, .056), (1, .045)); HUNDE = ((0, .044), (.25, .060), (.5, .056), (.8, .040), (1, .030))
    OJO, COLMILLO = (.68, .54, .0175), (.84, .084, .0165)
CUERPO = LARGO - CAB; N_H = 30  # huesos del cuerpo

# --- textura: a la izquierda, un trozo de cuerpo que se repite a lo largo; a la derecha, la cabeza, la boca, el ojo y el marfil
LADO, FINO = 1024, 2; T = LADO * FINO; MITAD = T // 2; ORILLA = 8 * FINO
color, alto, brillo = np.zeros((T, T, 3)), np.zeros((T, T)), np.full((T, T), .5)
def lin(*c): c = np.array(c) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
mez = lambda k, a, b: a + (b - a) * np.asarray(k)[..., None]
if ASPID: OSCURO, MEDIO, BORDE, SURCO, PANZA, RAYA, LABIO, COPA = lin(54, 42, 32), lin(88, 70, 50), lin(160, 114, 50), lin(30, 20, 12), lin(222, 170, 92), lin(140, 92, 40), lin(206, 152, 78), lin(84, 62, 42)
else: OSCURO, MEDIO, BORDE, SURCO, PANZA, RAYA, LABIO, COPA = lin(62, 70, 32), lin(98, 106, 50), lin(142, 144, 78), lin(28, 34, 14), lin(196, 190, 128), lin(122, 118, 66), lin(150, 156, 84), lin(94, 106, 50)
azar = np.random.default_rng(4)
# el cuerpo: u, alrededor desde el centro del vientre; v, a lo largo hacia la cabeza
FILAS, HILERAS, PLACAS = (26, 20, 14) if ASPID else (22, 18, 11); VUELTA = .60 if ASPID else .56  # escamas a lo largo de un trozo, alrededor y placas del vientre; metros que mide el trozo
v, u = np.mgrid[0:T, 0:MITAD]; v = (v + .5) / T; u = ((u + .5 - ORILLA) / (MITAD - 2 * ORILLA)) % 1
tono = azar.uniform(0, 1, (FILAS, HILERAS)); c = np.zeros(u.shape + (3,)) + SURCO; a = np.zeros(u.shape); hecho = np.zeros(u.shape, bool)
for d in range(2, -3, -1):  # cada escama monta sobre la de detrás: manda la más cercana a la cabeza
    fila = np.floor(v * FILAS).astype(int) + d; par = (fila % 2) * .5; col = np.floor(u * HILERAS - par + .5).astype(int); x = u * HILERAS - par - col; y = (fila + .5) - v * FILAS  # y crece hacia la punta, que mira a la cola
    r = np.sqrt((abs(x) / .56) ** 2 + (np.where(y > 0, y / 1.35, y / .8)) ** 2.0); dentro = (r < 1) & ~hecho; hecho |= dentro
    k = tono[fila % FILAS, col % HILERAS]; quilla = np.exp(-(x / .10) ** 2) * (.05 if ASPID else .16)
    cc = mez(.25 + .75 * k, OSCURO, MEDIO); cc = mez(paso(.70, .95, r) * (.80 if ASPID else .55), cc, BORDE); cc = mez(paso(.93, 1., r) * .8, cc, SURCO); cc = mez(paso(.2, -.7, y) * .6, cc, SURCO)
    c[dentro] = cc[dentro]; a[dentro] = (.55 + .30 * y + quilla - .55 * paso(.72, 1., r))[dentro]
lat = np.minimum(u, 1 - u); orla = .135 if ASPID else .165  # el vientre, de placas anchas con el borde curvo
q = v * PLACAS + 3.2 * lat ** 2 * 4; f = q % 1; placa = mez(paso(.0, .30, f), RAYA, PANZA) * (.94 + .06 * np.sin(np.floor(q) * 2.4))[..., None]; placa = mez(np.maximum(paso(.05, 0, f), paso(.985, 1, f)), placa, RAYA * .45)
k = paso(orla + .006, orla - .006, lat); c = mez(k, c, placa); a = a * (1 - k) + k * (.75 - .45 * f - .3 * paso(.06, 0, f)); c = mez(paso(.018, 0, abs(lat - orla)) * .6, c, SURCO)
c = mez(paso(orla + .10, orla, lat) * (1 - k) * .28, c, BORDE)  # el costado aclara hacia el vientre
color[:, :MITAD], alto[:, :MITAD], brillo[:, :MITAD] = c, a * 1.3, .40 + .12 * paso(.4, .9, a)
# la cabeza: tres bandas con rumbo (0 a 1) y h
def banda(v0, v1): i, j = int(v0 * T), int(v1 * T); y, x = np.mgrid[0:j - i, 0:MITAD]; return slice(i, j), (x + .5 - ORILLA) / (MITAD - 2 * ORILLA), (y + .5 - ORILLA) / (j - i - 2 * ORILLA)
ARRIBA, ABAJO, PALADAR, SUELO = (0, .42), (.42, .68), (.68, .80), (.80, .92)
def placas(x, h, semillas, ax, ah):
    """Placas de la cabeza: devuelve la distancia al surco más cercano y qué placa es."""
    d = np.full(x.shape + (2,), 9.); quien = np.zeros(x.shape, int)
    for i, (sx, sh) in enumerate(semillas):
        e = np.hypot((x - sx) * ax, (h - sh) * ah); m = e < d[..., 0]; d[..., 1] = np.where(m, d[..., 0], np.minimum(d[..., 1], e)); d[..., 0] = np.where(m, e, d[..., 0]); quien[m] = i
    return d[..., 1] - d[..., 0], quien
def pinta_cabeza(donde, arriba):
    s, x, h = banda(*donde); fuera = np.minimum(x, 1 - x); r = random.Random(9); S = []
    hileras = ((.045, 8), (.15, 7), (.27, 6), (.40, 5)) if ASPID and arriba else ((.04, 10), (.115, 10), (.20, 10), (.285, 10), (.37, 9), (.455, 9)) if arriba else ((.05, 9), (.17, 8), (.30, 6), (.42, 6))
    for i, (fx, n) in enumerate(hileras):
        for j in range(n + 1): hh, xx = (j + .5 * (i % 2)) / n + r.uniform(-.022, .022), fx + r.uniform(-.012, .012); S += [(xx, hh), (1 - xx, hh)]
    if arriba: S += [(.5, .72), (.5, .50), (.5, .94)] if ASPID else [(.5, .97), (.5, .86)]
    d, quien = placas(x, h, S, 1.0 if ASPID else 1.15, 1.25); n = np.random.default_rng(2).uniform(0, 1, len(S) // 2 + 2)[quien // 2]
    if arriba: c = mez(paso(.06, .24 if ASPID else .30, fuera) * (1 - .15 * n), LABIO, COPA); c = mez(n * .35, c, MEDIO); c = mez(paso(.28, 0, h) * .5, c, OSCURO)
    else: c = mez(paso(.0, .35, fuera), LABIO, PANZA); c = mez(n * .15, c, RAYA)
    lomo = mez(paso(.10, .32, fuera), mez(.4, MEDIO, BORDE), mez(.5, OSCURO, MEDIO)) if arriba else mez(paso(*((.21, .26) if ASPID else (.13, .20)), fuera), mez(.4, MEDIO, BORDE), PANZA); c = mez(paso(.48, .02, h), c, lomo)  # en la nuca, los tonos del cuerpo
    ancho = .022 if arriba else .014; surco = paso(ancho, 0, d); c = mez(paso(ancho * 3, ancho, d) * .22, c, BORDE); c = mez(surco * .85, c, SURCO if arriba else RAYA * .5); a = .9 * paso(0, .06, d)
    if arriba:  # párpado oscuro alrededor del ojo y narina
        oh, ox, orr = OJO; e = np.hypot((fuera - (1 - ox) * .5 - .0) * (3.1 * suaves(ANCHO, oh)), (h - oh) * CAB) / orr
        c = mez(paso(1.5, 1.05, e) * .85, c, SURCO); e = np.hypot((fuera - .22) * 1.0, (h - .945) * 1.6) / .034; c = mez(paso(1.15, .8, e), c, SURCO * .3); a = a - 1.6 * paso(1.3, .5, e)
    c = mez(paso(.030, 0, fuera) * .5, c, SURCO)
    color[s, MITAD:], alto[s, MITAD:], brillo[s, MITAD:] = c, a * 1.5, .36 + .1 * surco
pinta_cabeza(ARRIBA, True); pinta_cabeza(ABAJO, False)
ROSA, HONDO = (lin(214, 142, 142), lin(110, 48, 50)) if ASPID else (lin(186, 92, 86), lin(58, 14, 14))
for donde in (PALADAR, SUELO):
    s, x, h = banda(*donde); hoyo = 1 - paso(.0, .60, h); pliegue = .5 + .5 * np.sin(h * 46 + 5 * (x - .5) ** 2 * 8); c = mez(hoyo, ROSA * 1., HONDO); c = mez(pliegue * .10, c, HONDO); c = mez(paso(.10, .03, np.minimum(x, 1 - x)) * .5, c, LABIO)
    if donde == SUELO: k = paso(.17, .12, abs(x - .5)) * paso(.95, .86, h); c = mez(k * .5, c, ROSA * 1.15); c = mez(paso(.02, 0, abs(x - .5)) * k * .6, c, HONDO)
    color[s, MITAD:], alto[s, MITAD:], brillo[s, MITAD:] = c, pliegue * .15, .30
i = int(.93 * T); j = T - i; y, x = np.mgrid[0:j, 0:j]; x, y = [(q + .5) / j * 2 - 1 for q in (x, y)]; r = np.hypot(x, y)  # el ojo, visto de frente
if ASPID: c = mez(paso(.55, .95, r), lin(10, 7, 5), lin(70, 44, 22))
else: fibra = .82 + .18 * np.sin(np.arctan2(y, x) * 26 + r * 9); c = mez(paso(.35, .95, r), lin(255, 214, 24), lin(214, 140, 6)) * fibra[..., None]; c = mez(paso(1.12, .88, np.hypot(x / .20, y / .86)), c, lin(6, 5, 3)); c = mez(paso(.90, 1., r), c, lin(30, 24, 8))
color[i:, MITAD:MITAD + j], brillo[i:, MITAD:MITAD + j], alto[i:, MITAD:MITAD + j] = c, .06, 0
color[i:, MITAD + j:], brillo[i:, MITAD + j:], alto[i:, MITAD + j:] = lin(238, 226, 196), .25, 0
mancha = sum(np.roll(np.kron(azar.uniform(-1, 1, (n, n)), np.ones((T // n, T // n))), n, 0) for n in (128, 256, 512)) / 3; color *= (1 + .10 * mancha)[..., None] * (np.array((.62, .62, .62)) if ASPID else np.array((.70, .62, .60)))  # el sol del juego aclara mucho; piel usada: ni un tono limpio
reduce = lambda m: m.reshape(LADO, FINO, LADO, FINO, -1).mean((1, 3))
g = 5. * FINO; dx, dy = (np.roll(alto, -1, 1) - np.roll(alto, 1, 1)) / 2 * g, (np.roll(alto, -1, 0) - np.roll(alto, 1, 0)) / 2 * g; n = np.stack((-dx, -dy, np.ones_like(dx)), -1); n = reduce(n / np.linalg.norm(n, axis=-1, keepdims=True))
def imagen(nombre, m, datos=False):
    im = bpy.data.images.new(nombre, LADO, LADO, alpha=False); im.colorspace_settings.name = 'Non-Color' if datos else 'sRGB'
    m = np.clip(m, 0, 1); m = m if datos else np.where(m <= .0031308, m * 12.92, 1.055 * m ** (1 / 2.4) - .055); im.pixels.foreach_set(np.concatenate((m, np.ones((LADO, LADO, 1))), -1).astype(np.float32).ravel()); im.pack(); return im
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
mat = bpy.data.materials.new('serpiente'); mat.use_nodes = True; t = mat.node_tree; pr = t.nodes['Principled BSDF']; mat.use_backface_culling = False
def nodo(tipo, im=None): o = t.nodes.new(tipo); o.image = im if im else None; return o
def tex(nombre, m, datos=False): o = t.nodes.new('ShaderNodeTexImage'); o.image = imagen(nombre, m, datos); return o
b = reduce(brillo); t.links.new(tex('color', reduce(color)).outputs[0], pr.inputs['Base Color']); sep = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(tex('orm', np.concatenate((b * 0 + 1, b, b * 0), -1), True).outputs[0], sep.inputs[0]); t.links.new(sep.outputs[1], pr.inputs['Roughness'])
nm = t.nodes.new('ShaderNodeNormalMap'); t.links.new(tex('normal', n * .5 + .5, True).outputs[0], nm.inputs['Color']); t.links.new(nm.outputs[0], pr.inputs['Normal'])

# --- malla
bm = bmesh.new(); uvs = bm.loops.layers.uv.new('UVMap')
pesos, abierta = {}, {}  # de cada vértice: {hueso: peso}, y su sitio con la capucha abierta
def rejilla(P, UV, W, H=None, alreves=False):
    """P[i][j]: puntos; UV[i][j]: sitio en la textura; W[i][j]: huesos."""
    vs = [[bm.verts.new(p) for p in f] for f in P]
    for i, f in enumerate(vs):
        for j, x in enumerate(f):
            pesos[x] = W[i][j]
            if H: abierta[x] = H[i][j]
    for i in range(len(vs) - 1):
        for j in range(len(vs[0]) - 1):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; q = q[::-1] if alreves else q
            c = bm.faces.new([vs[a][b] for a, b in q]); c.smooth = True
            for l, (a, b) in zip(c.loops, q): l[uvs].uv = UV[a][b]
sep_h = CUERPO / (N_H - 1); poner = lambda x, z, s: V((x, -s, z))
def hueso(s):
    x = min(N_H - 1.0001, max(0, s / sep_h)); i = int(x); w = paso(.0, 1., x - i) * .35 + (x - i) * .65; return {f'cuerpo_{i + 1}' if i < N_H - 1 else 'cabeza': 1 - w, f'cuerpo_{i + 2}' if i + 1 < N_H - 1 else 'cabeza': w}
sig = lambda x, e: math.copysign(abs(x) ** e, x)
CARAS = 28; FI = [-pi / 2 + 2 * pi * j / CARAS for j in range(CARAS + 1)]  # desde el centro del vientre
col_u = lambda k: (ORILLA + k * (MITAD - 2 * ORILLA)) / T; en_banda = lambda b, x, h: (.5 + col_u(x), b[0] + ORILLA / T + h * (b[1] - b[0] - 2 * ORILLA / T))
# cabeza. El mismo contorno para las dos quijadas, partido por el labio
hs = np.concatenate((np.linspace(0, BISAGRA, 8), np.linspace(BISAGRA, .86, 13)[1:], .86 + .14 * np.sin(np.linspace(0, pi / 2, 8))[1:])); i_b = 7; GAJOS = CARAS // 2
def punta(h): return math.sqrt(max(0, 1 - max(0, (h - .86) / .14) ** 2.4)) ** .85
labio = lambda h: .006 * math.sin(pi * min(1, h / .9)) * (1 if ASPID else 1.6) if h > 0 else 0
def corte(h, f, arriba):
    w, z = float(suaves(ANCHO, h)) if h > .03 else float(tramos(ANCHO, h)), float((suaves if h > .03 else tramos)(SUBE if arriba else HUNDE, h)); k = punta(h); e = .88 if arriba else .92; c, s = math.cos(f), math.sin(f)
    x, y = w * k * sig(c, e), z * k * sig(s, e)
    if arriba:  # ceja: visera sobre el ojo que cae hacia el morro, y sien hundida delante de él
        oh, ox, orr = OJO; g = abs(f / pi - .5) * 2; ceja = math.exp(-((g - ox + .17 + .20 * (h - oh)) / .10) ** 2) * float(paso(oh - .26, oh - .02, h) * paso(oh + .24, oh + .06, h)); m = (.0035 if ASPID else .0200) * ceja; hoyo = math.exp(-((g - ox) / .13) ** 2 - ((h - oh - .03) / .12) ** 2) * (.003 if ASPID else .010)
        x += math.copysign(m * .8 - hoyo, c); y += m * .75
    return x, y + labio(h) * (1 if h > 0 else 0)
P, UV, W, H = [], [], [], []
for s in np.concatenate((np.linspace(0, .12, 6)[:-1], np.arange(.12, CUERPO - .48, .032 if ASPID else .026), np.linspace(CUERPO - .48, CUERPO, 24))):
    r = float(suaves(GORDO, s / CUERPO)) if s > .06 else float(tramos(GORDO, s / CUERPO)); d = CUERPO - s; cap = float(paso(.46, .15, d) * (.35 + .65 * paso(0, .11, d))) * float(paso(-.02, .035, d))
    e = float(paso(.10, 0, d)); nuca = [poner(*corte(0, f, math.sin(f) >= -1e-9), s) for f in FI]  # la sección se hace de cabeza poco a poco
    P.append([poner(r * math.cos(f), r * math.sin(f), s).lerp(q, e) for f, q in zip(FI, nuca)]); UV.append([(col_u(j / CARAS), s / VUELTA) for j in range(CARAS + 1)]); W.append([hueso(s)] * (CARAS + 1))
    H.append([p.lerp(poner(.138 * (k := math.cos(f)) * (.42 + .58 * k * k), (.030 if math.sin(f) > 0 else .020) * sig(math.sin(f), .8) + .010 - .022 * k * k, s), cap) for p, f in zip(P[-1], FI)])
rejilla(P, UV, W, H)
HOLGURA, ABRE = .0009, BISAGRA + .30  # la comisura cede poco a poco, y al abrir la boca la mejilla se estira en curva
for arriba, banda_ in ((True, ARRIBA), (False, ABAJO)):
    P, UV, W = [], [], []
    for i, h in enumerate(hs):
        F = [pi * j / GAJOS for j in range(GAJOS + 1)] if arriba else [-pi * j / GAJOS for j in range(GAJOS + 1)]; F = F if i else F; k = 1 if arriba else 1 - .035 * float(paso(BISAGRA, 1, h)); f_ = []; w_ = []
        for f in F:
            x, z = corte(h, f, arriba); f_.append(poner(x, z - (HOLGURA if not arriba and i > i_b else 0), CUERPO + h * k * CAB)); q = 0 if arriba else float(paso(BISAGRA - .20 * min(1, abs(math.sin(f)) * 2), ABRE, h)); w_.append({'cabeza': 1 - q, 'mandibula': q})
        P.append(f_); W.append(w_); UV.append([en_banda(banda_, j / GAJOS, h) for j in range(GAJOS + 1)])
    rejilla(P, UV, W, alreves=not arriba)
    P, UV, W = [], [], []  # por dentro: paladar o suelo de la boca
    for i, h in enumerate(hs[i_b:], i_b):
        k = 1 if arriba else 1 - .035 * float(paso(BISAGRA, 1, h)); x0, z0 = corte(h, 0 if arriba else -0., arriba); hondo = float(suaves(SUBE if arriba else HUNDE, h)) * punta(h) * (.62 if arriba else .55) * float(paso(BISAGRA, BISAGRA + .22, h)) * (1 if arriba else -1); q = 0 if arriba else float(paso(BISAGRA, ABRE, h)); f_ = []
        for j in range(13): t_ = 1 - j / 6; f_.append(poner(x0 * t_, z0 - (0 if arriba or i == i_b else HOLGURA) + hondo * (1 - abs(t_) ** 3), CUERPO + h * k * CAB))
        P.append(f_); W.append([{'cabeza': 1 - q, 'mandibula': q}] * 13); UV.append([en_banda(PALADAR if arriba else SUELO, j / 12, (h - BISAGRA) / (1 - BISAGRA)) for j in range(13)])
    rejilla(P, UV, W, alreves=arriba)
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-4)
def esfera(c, r, mira, w):
    """Ojo: la textura va de frente, hacia «mira»."""
    m = V(mira).normalized(); lado = V((0, 0, 1)).cross(m).normalized(); arr = m.cross(lado); P, UV = [], []
    for i in range(9):
        a = pi * .62 * i / 8; P.append([V(c) + r * (m * math.cos(a) + (lado * math.cos(b) + arr * math.sin(b)) * math.sin(a)) for b in [2 * pi * j / 16 for j in range(17)]])
        k = min(1, a / (pi * .42)) * .96; UV.append([(.5 + .035 * (1 + k * math.cos(b)), .93 + .035 * (1 + k * math.sin(b))) for b in [2 * pi * j / 16 for j in range(17)]])
    rejilla(P, UV, [[w] * 17] * 9)
def diente(c, abajo, atras, r, w):
    P = [[V(c) + V((r * (1 - i / 6) ** .8 * math.cos(b), r * (1 - i / 6) ** .8 * math.sin(b) + atras * (i / 6) ** 2, -abajo * i / 6)) for b in [-2 * pi * j / 8 for j in range(9)]] for i in range(7)]; rejilla(P, [[(.80, .965)] * 9] * 7, [[w] * 9] * 7)
oh, ox, orr = OJO
for s in (1, -1):
    f = pi / 2 - s * ox * pi / 2; x, z = corte(oh, f, True); esfera(poner(x - s * orr * (.68 if ASPID else .55), z - .001, CUERPO + oh * CAB), orr, (s, -.38 if ASPID else -.60, .10), {'cabeza': 1})
    ch, cl, cr = COLMILLO; x, _ = corte(ch, 0, True); diente(poner(s * x * .70, labio(ch) + .008, CUERPO + ch * CAB), cl, cl * .28, cr, {'colmillos': 1})
    if not ASPID: x, _ = corte(.88, 0, False); diente(poner(s * x * .72, labio(.88) - .010, CUERPO + .86 * CAB), -.024, .006, .0042, {'mandibula': 1}); diente(poner(s * .040, labio(.72) + .008, CUERPO + .70 * CAB), .022, .006, .0036, {'colmillos': 1})
bm.verts.index_update(); peso_i = [pesos[x] for x in bm.verts]; me = bpy.data.meshes.new(PERSONAJE)
me_o = bpy.data.objects.new(PERSONAJE, me); abre = [(x.index, abierta[x]) for x in bm.verts if x in abierta]; bm.to_mesh(me); sc.collection.objects.link(me_o); me.materials.append(mat)
if ASPID:
    me_o.shape_key_add(name='Basis'); k = me_o.shape_key_add(name='capucha')
    for i, q in abre: k.data[i].co = q
# --- huesos: sueltos los del cuerpo, porque el juego coloca cada uno en su punto del camino
rig = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto')); sc.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
def nuevo(n, s, z=0, padre=None): b = rig.data.edit_bones.new(n); b.head, b.tail = poner(0, z, s), poner(0, z, s + .04); b.roll = 0; b.parent = rig.data.edit_bones[padre] if padre else None
for i in range(N_H - 1): nuevo(f'cuerpo_{i + 1}', i * sep_h)
nuevo('cabeza', CUERPO); nuevo('mandibula', CUERPO + BISAGRA * CAB, labio(BISAGRA), 'cabeza'); nuevo('colmillos', CUERPO + COLMILLO[0] * CAB, labio(COLMILLO[0]) + .008, 'cabeza'); bpy.ops.object.mode_set(mode='OBJECT')
for n in {h for w in peso_i for h in w}: g = me_o.vertex_groups.new(name=n); [g.add([i], w[n], 'REPLACE') for i, w in enumerate(peso_i) if w.get(n, 0) > .001]
me_o.parent = rig; me_o.modifiers.new('Esqueleto', 'ARMATURE').object = rig
print('caras', len(me.polygons)); bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/horneado.blend')
bpy.ops.export_scene.gltf(filepath=OBRA + '/crudo.glb', export_format='GLB', export_image_format='WEBP', export_image_quality=88, export_animations=False, export_yup=True, export_skins=True, export_morph=ASPID, export_morph_normal=ASPID, export_vertex_color='NONE')
