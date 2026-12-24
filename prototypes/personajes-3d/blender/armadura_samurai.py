# Viste al Samurái: armadura lacada en rojo, casco con cuernos, máscara y katana. Todo es geometría propia.
from sastre import *
material('laca', 'laca', (.16, .008, .007), (.36, .022, .014), filas=True); material('lacal', 'laca', (.16, .008, .007), (.36, .022, .014)); material('negro', 'tela', (.012, .010, .013), (.036, .030, .036))
material('oro', 'metal', (.55, .30, .08), (.80, .52, .17)); material('cordon', 'tela', (.20, .012, .012), (.42, .035, .030)); material('hoja_k', 'metal', (.45, .46, .48), (.72, .73, .75))
ACABADO['piel'] = dict(valor=.80)

prenda('mono', 'negro', .10, ZN + .01, .009, 1.97, (.058, .035), 5)
faldon('hakama', 'negro', ZT - .02, ZR - .08, .10, 18, .020, .014)
prenda('pechera', 'lacal', ZH - .17, ZN - .01, .020, -.10, (.095, .12), 12, ribete='oro')
f = lamelar('do', 'laca', ZT - .015, ZH - .115, 6, .021, .010)
pesar(tubo('do_r', [f(i / 64, 0) for i in range(64)], .006, 'oro'), tronco); pesar(tubo('do_b', [f(i / 64, 1) for i in range(64)], .005, 'oro'), tronco)
for g in (0, 50, -50, 100, -100, 150, -150): colgante(f'kusazuri{g}', 'laca', g, 21, ZT - .045, ZR + .13, 5, .034, 'oro', .075)
for i in range(3): banda(f'obi{i}', 'cordon', ZT + .012 - .020 * i, ZT - .006 - .020 * i, .034, .008)
for x in (-.030, .030): esfera('nudo', cen(x * 4, talle(0, ZT) + .050, ZT - .01), .026, 'cordon', tronco, (1.3, .7, .9))
for l in 'lr':
    hombrera('sode', 'laca', l, 1.05, .30, 6, .045, 'oro'); aro('kote', l, 'lowerarm', 'hand', .16, .95, .012, 'lacal', 'oro')
    aro('suneate', l, 'calf', 'foot', .06, .92, .014, 'lacal', 'oro'); escarpe(l, 'negro', 0)
    cupula('rodela_' + l, H['calf_' + l] + V((0, -.020, 0)), V((0, -1, 0)), (.062, .070, .055), 1.4, 'lacal', lambda p, l=l: {'thigh_' + l: .5, 'calf_' + l: .5})

# --- kabuto: cuenco, cubrenuca, visera, cuernos y penacho
concha('kabuto', 'lacal', lambda g: ZO + .045 - .020 * paso(60, 120, abs(g)), .026)
for i in range(4):
    def shikoro(u, v, i=i):
        g = math.radians(mezcla(-148 + 4 * i, 148 - 4 * i, u)); r = 1.02 + .13 * i + .20 * v
        return V((math.sin(g) * (CX + .026) * r, CR.y + math.cos(g) * (CY + .026) * r, ZO + .040 - .036 * i - .048 * v))
    o = rejilla(f'shikoro{i}', shikoro, 40, 3, 'lacal'); grosor(o, .004); pesar(o, cabeza); pesar(tubo(f'shikoro_r{i}', [shikoro(k / 40, 1) for k in range(41)], .0045, 'oro', False), cabeza)
def visera(u, v):
    g = math.radians(mezcla(-62, 62, u)); r = 1 + .34 * v * math.cos(g * 1.15); return V((math.sin(g) * (CX + .028) * r, CR.y - math.cos(g) * (CY + .028) * r, ZO + .050 - .012 * v))
o = rejilla('visera', visera, 24, 4, 'lacal'); grosor(o, .004); pesar(o, cabeza); pesar(tubo('visera_r', [visera(k / 24, 1) for k in range(25)], .004, 'oro', False), cabeza)
fr = V((0, CR.y - CY - .046, ZO + .085))
for s in (1, -1):
    def cuerno(u, v, s=s):
        a = v * 1.25; c = fr + V((s * (.020 + .115 * math.sin(a)), -.012 - .010 * v, .175 * v ** 1.15)); w = .022 * (1 - v) ** .55 + .001
        return c + V((s * w * math.cos(a) * (u * 2 - 1), 0, -w * math.sin(a) * (u * 2 - 1)))
    o = rejilla('cuerno', cuerno, 3, 16, 'oro'); grosor(o, .006); pesar(o, cabeza)
esfera('emblema', fr + V((0, -.006, .004)), .032, 'oro', cabeza, (1, .35, 1))
esfera('tehen', V((0, CR.y, CR.z + CZ + .028)), .020, 'oro', cabeza)
r = []
for i in range(210):
    a = random.uniform(-.5, .5); r.append((V((random.uniform(-.010, .010), CR.y + .01, CR.z + CZ + .035)), V((math.sin(a) * .5, random.uniform(.5, 1.1), random.uniform(.3, 1.0))), random.uniform(.22, .36)))
pesar(mechones('penacho', r, (.62, .55, .50), .010, .24), cabeza)
# --- máscara
bm = trozo(lambda c: ZO - .16 < c.z < ZO - .015 and c.y < CR.y + .02, [lambda c: c.z - (ZO - .028 - .010 * math.cos(c.x * 45)), lambda c: ZO - .135 - c.z, lambda c: c.y - (CR.y - .005)], .009, 10)
lz = bordes(bm); pesar(objeto('menpo', bm, 'lacal'), cabeza)
for i, l in enumerate(lz): pesar(tubo(f'menpo_r{i}', l, .004, 'oro'), cabeza)
r = [(V((s * random.uniform(.008, .042), CR.y - CY - .004 + .012 * random.random(), ZO - .062)), V((s * 1.0, -.35, -.45)), .045) for s in (1, -1) for _ in range(28)]
pesar(mechones('bigote', r, (.60, .55, .50), .005, .01), cabeza)

# --- katana en la mano y vaina en la cintura
q = agarre('r')
tallo(q, 'tsuka', [(0, -.20), (.014, -.195), (.0155, -.10), (.0145, .055), (0, .06)], 'negro', 'r'); tallo(q, 'tsuba', [(0, .056), (.040, .057), (.042, .062), (.040, .067), (0, .068)], 'oro', 'r', 20); tallo(q, 'kashira', [(0, -.212), (.016, -.206), (.016, -.188)], 'oro', 'r')
filo(q, 'katana', 'hoja_k', 'r', .066, .82, .0165, -.045, .0048, lambda v: 1 if v < .94 else ((1 - v) / .06) ** .7)
p0, p1 = cen(math.radians(62), talle(1.1, ZT) + .065, ZT + .03), cen(math.radians(120), .60, ZT - .20)
pesar(tubo('vaina', [p0.lerp(p1, i / 12) + V((0, 0, .03 * math.sin(math.pi * i / 12))) for i in range(13)], .019, 'lacal', False, 10), lambda p: {'pelvis': 1})

quitar(cuerpo, lambda p: p.z < ZN - .02 and por_brazo(p) < 1.9 or p.z > ZO + .07)
terminar(); ver_prueba()
