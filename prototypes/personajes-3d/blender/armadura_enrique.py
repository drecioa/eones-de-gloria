# Viste a Enrique V: bacinete con corona, armadura de placas, sobreveste en cuarteles rojos y azules, capa y espada.
from ropero import *
prenda('cota', 'malla', .10, ZN + .01, .008, 1.95, (.064, .045), 4); arnes('placa', 'oro'); faldon('falda_m', 'malla', ZT, ZR + .10, .070, 12, .008, .012); faldon('tabardo', 'rojo', ZT, ZR + .04, .085, 12, .012, .022, (0, 8)); prenda('sayo', 'rojo', ZT - .04, ZN - .035, .024, -.03, (.095, .11), 9, None, 'oro'); sup = superficie('sayo')[0]
for n in ('sayo', 'tabardo'): o = bpy.data.objects[n]; teñir(o, 'azul', lambda p: (p.x > 0) == (p.z > (ZT + .10 if p.z > ZT - .02 else 0)))
def lis(x, z): return (x / .010) ** 2 + ((z - .006) / .028) ** 2 < 1 or abs(z + .008) < .004 and abs(x) < .018 or (math.hypot(abs(x) - .015, z - .008) < .009)
for x0, z0 in ((.075, ZH - .09), (.040, ZH - .16), (.105, ZH - .16), (-.060, ZT + .04), (-.100, ZT + .075)): divisa('sayo', 'oro', lambda x, z: lis(x - x0, z - z0))
for z0 in (ZH - .09, ZH - .145): divisa('sayo', 'oro', lambda x, z: ((x + .075) / .042) ** 2 + ((z - z0) / .010) ** 2 < 1 or math.hypot(x + .112, z - z0 - .010) < .013 or any(abs(x - a) < .004 and -.022 < z - z0 < 0 for a in (-.100, -.080, -.060, -.045)))
lazo_cinto('oro', 'oro', -.02, .044, .042); capote('rojo', ('sayo',), 1.04, .06); broches('oro', .12, -.02, .030, sup); casco('placa', .046, -.110, -.120, 42, .026, 'oro', cara=(74, -.125)); aureola('oro', 8, .046, .028, .070, .032, 'laca_a'); pesar(tubo('cresta', [V((0, CR.y - (CY + .028) * math.cos(a), CR.z + (CZ + .028) * math.sin(a))) for a in [math.pi * i / 20 for i in range(5, 18)]], .007, 'placa', False), cabeza)
espada('r', .94, .031, 0, ('oro', .20), 'cuero_r', 'oro', de=-.10); fin(1.9, True, .05, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
