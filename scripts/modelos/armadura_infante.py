# Viste al soldado de infantería que desembarca en el «Día D» de Eisenhower: casco M1, cazadora de campaña, correajes con cartucheras, polainas de lona y Garand. Solo sale unos segundos, detrás de su general.
from ropero import *
from mathutils import noise
material('oliva_i', 'tela', (.052, .044, .020), (.125, .108, .052)); material('lona_i', 'tela', (.150, .118, .062), (.300, .245, .140)); material('caza_i', 'tela', (.092, .076, .038), (.190, .160, .086)); material('casco_i', 'cuero', (.042, .042, .020), (.092, .092, .046), rug=(.62, .85), oxido=(.20, .15, .10)); material('bota_i', 'cuero', (.085, .042, .020), (.200, .105, .052))
material('nogal_i', 'madera', (.11, .048, .020), (.28, .135, .060)); material('pavon_i', 'metal', (.050, .052, .056), (.17, .175, .185))
pantalon('oliva_i', sep=.022)
prenda('cazadora', 'caza_i', ZC - .03, ZN + .010, .020, 1.88, (.066, .050), 9, lambda c, n: .006 * noise.noise(V((c.x * 14, c.y * 10, c.z * 24)))); sup = superficie('cazadora')[0]
faldon('faldones', 'caza_i', ZT, ZC - .08, .034, 8, .006, .018, (0, 2)); cuello_alto('caza_i', .035, None, .016); botones(sup, (0,), ZT + .04, ZN - .06, 6, 'pavon_i', .008); lazo_cinto('lona_i', 'pavon_i', 0, .046, .030)
for g in (-78, -56, -34, 34, 56, 78, 112, -112): c = cen(math.radians(g), talle(math.radians(g), ZT) + .052, ZT - .008); bloque('cartuchera', 'lona_i', mira(c, (c.x, c.y, 0)), (.054, .082, .034), tronco, .008); bloque('tapa', 'lona_i', mira(c + V((c.x, c.y, 0)).normalized() * .012 + V((0, 0, .022)), (c.x, c.y, 0)), (.058, .038, .024), tronco, .006)
for s in (1, -1): correa('lona_i', sup, s * .100, ZH + .005, s * .080, ZT + .01, .036, .010)
m = en('spine_03'); bloque('macuto', 'lona_i', Matrix.Translation(ante(sup, 0, ZH - .17, .060, 1)), (.25, .11, .27), m, .030); bloque('macuto_t', 'lona_i', Matrix.Translation(ante(sup, 0, ZH - .10, .075, 1)), (.26, .12, .12), m, .025); pesar(tubo('manta', [ante(sup, x, ZH - .005, .075, 1) for x in (-.15, 0, .15)], .042, 'oliva_i', False, 12), m)
c = cen(math.radians(150), talle(math.radians(150), ZT) + .060, ZT - .075); bloque('cantimplora', 'lona_i', mira(c, (c.x, c.y, 0)), (.110, .150, .055), en('pelvis'), .026)
for l in 'lr':
    aro('polaina', l, 'calf', 'foot', .50, 1.02, .021, 'lona_i'); aro('bocamanga', l, 'lowerarm', 'hand', .80, .97, .020, 'caza_i')
zapatos('bota_i'); casco('casco_i', .052, .004, -.024, 78, .040, 'casco_i', .10)
for s in (1, -1): pesar(tubo('barbuquejo', [V((s * (CX + .012) * (1 - .55 * t), CR.y - .030 - .035 * t, ZO + .01 - .140 * t)) for t in [i / 8 for i in range(9)]], .0055, 'lona_i', False), cabeza)
fusil(largo_=.66, bayoneta=0, madera='nogal_i', metal='pavon_i', oro='pavon_i', de=.44); fin(1.86, True, .06, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
