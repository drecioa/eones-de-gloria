# Viste a Juana de Arco: arnés de placas, gorjal, sobreveste azul sembrada de lises de oro y melena lisa hasta los hombros.
from ropero import *
material('azul_j', 'tela', (.020, .050, .220), (.050, .130, .450))  # azul real

# --- melena lisa propia: un casquete ceñido al cráneo que cae en mechones hasta poco antes de los hombros
piel = arbol
cima = piel.ray_cast(V((0, CR.y, 3)), V((0, 0, -1)))[0].z; ZE = cima - .105; ZP = H['clavicle_l'].z + .080  # ecuador del cráneo y largo del pelo
C = V((0, (piel.ray_cast(V((0, -1, ZE + .05)), V((0, 1, 0)))[0].y + piel.ray_cast(V((0, 1, ZE + .05)), V((0, -1, 0)))[0].y) / 2, ZE))
NU, NV, NC = 96, 28, 12
def radio_(d): h = piel.ray_cast(C, d); return min(.125, (h[0] - C).length) if h[0] else .1
R = [[radio_(V((math.sin(2 * math.pi * u / NU) * math.cos(e), -math.cos(2 * math.pi * u / NU) * math.cos(e), math.sin(e)))) for u in range(NU)] for e in [math.pi / 2 * (1 - k / NC) for k in range(NC + 1)]]
R = [[sum(f[(u + k) % NU] for k in (-2, -1, 0, 1, 2)) / 5 for u in range(NU)] for f in R]  # las orejas no hacen bulto
mech = lambda u: math.sin(u * 2.399) * .5 + math.sin(u * .9 + 1.3) * .5  # cada columna es un mechón, con su largo
def flanco(u): a = 2 * math.pi * u / NU; return paso(1.05, 1.40, abs(math.atan2(math.sin(a), math.cos(a))))  # 0 en la cara, 1 a los lados y detrás
def columna(u, t, extra):
    a = 2 * math.pi * u / NU; da = abs(math.atan2(math.sin(a), math.cos(a))); k = flanco(u); mejilla = k * (1 - paso(1.6, 2.2, da))
    p = C + V((math.sin(a), -math.cos(a), 0)) * (R[NC][u] + .008 + extra * k + .003 * (u % 3 - 1) * t) * (1 - (.10 + .14 * mejilla) * t * k)
    p.z = ZE + (ZP + .022 * mech(u) - ZE) * k * t; return p
def falta(u):  # cuánto hay que abrir la caída para que no toque orejas ni cuello
    m = 0.
    for i in range(1, 17):
        p = columna(u, i / 16, 0.); q, n, _, d = piel.find_nearest(p); m = max(m, d + .010 if (p - q).dot(n) < 0 else .010 - d)
    return min(.04, max(0., m))
EX = [falta(u) for u in range(NU)]
for _ in range(2): EX = [max(EX[(u + k) % NU] for k in (-1, 0, 1)) for u in range(NU)]
for _ in range(3): EX = [sum(EX[(u + k) % NU] for k in (-1, 0, 1)) / 3 for u in range(NU)]
def pelo(uu, vv):
    u = round(uu * NU) % NU; iv = round(vv * NV); a = 2 * math.pi * u / NU; k = flanco(u)
    if iv <= NC:
        e = math.pi / 2 * (1 - iv / NC); d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        p = C + d * (R[iv][u] + .008 + EX[u] * k * (lambda x: x * x * (3 - 2 * x))(max(0., (iv - 4) / (NC - 4))))
    else: p = columna(u, (iv - NC) / (NV - NC), EX[u])
    zf = ZO + .034  # flequillo fino y recto sobre las cejas, pegado a la frente
    if p.z < zf and k < 1: q, n = piel.find_nearest(V((p.x, p.y, zf)))[:2]; p = p.lerp(q + n * .005, 1 - k)
    return p
pesar(rejilla('melena', pelo, NU, NV, tinte_pelo((.075, .040, .022)), True), cabeza)

# --- arnés: malla debajo, placas en brazos y piernas, gorjal y sobreveste heráldica
prenda('cota', 'malla', .12, ZN + .01, .008, 1.95, (.064, .045), 4)
prenda('sayo', 'azul_j', ZT - .03, ZN - .03, .020, -.02, (.080, .085), 10); faldon('sobreveste', 'azul_j', ZT - .01, ZR + .10, .075, 14, .014, .022, (0, 10))
def lis(x, z): return (x / .010) ** 2 + ((z - .006) / .028) ** 2 < 1 or abs(z + .008) < .004 and abs(x) < .018 or math.hypot(abs(x) - .015, z - .008) < .009
siembra = lambda x, z: abs(x) < .135 and any(lis((x - .100 * (i + (j % 2) / 2)) / 1.6, (z - ZH + .085 + .105 * j) / 1.6) for j in range(8) for i in range(-3, 3))
for cara in (-1, 1): divisa('sayo', 'oro', siembra, cara, 3); divisa('sobreveste', 'oro', siembra, cara, 3)
lazo_cinto('cuero_c', 'oro', 0, .036, .034); cuello_alto('placa', .050, 'oro', .014)
arnes('placa', 'oro')
for l in 'lr': aro('canon', l, 'upperarm', 'lowerarm', .34, .90, .014, 'placa', 'oro')  # el brazo, cerrado en placa
fin(1.9, True, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
