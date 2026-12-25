# Viste a Harriet Tubman: vestido oscuro, mantón pardo, pañuelo en la cabeza, zurrón, revólver al cinto y farol.
from ropero import *
material('cuadros', 'tela', (.055, .030, .022), (.14, .085, .060), franjas=('z', 30, (.10, .070, .030)))
largueza('cuadros', None, .055, .15, 1.8, (.066, .05)); sup = superficie('tunica')[0]; botones(sup, (0,), ZT + .05, ZN - .05, 6, 'marfil', .009); colgante('delantal', 'lino', 0, 30, ZT - .02, ZR - .24, 1, .052, None, .165); lazo_cinto('cuero_n', 'laton', 0, .040, .030); chal('pardo', (.11, .070, .042), .200, .036); capote('pardo', ('tunica',), .70, .05)
m = en('pelvis'); c = cen(math.radians(82), talle(1.43, ZT) + .13, ZT - .14); bloque('zurron', 'cuero_c', Matrix.Translation(c) @ Matrix.Rotation(1.45, 4, 'Z'), (.20, .075, .17), m, .02); bloque('solapa_z', 'cuero_n', Matrix.Translation(c + V((.040, 0, .035))) @ Matrix.Rotation(1.45, 4, 'Z'), (.205, .012, .10), m, .006)
zapatos('cuero_n'); concha('panuelo', 'ocre', lambda g: ZO + (.054 if abs(g) < 60 else mezcla(.054, -.050, paso(60, 105, abs(g)))), .014, .02); esfera('nudo_p', V((0, CR.y - CY - .014, ZO + .098)), .022, 'ocre', cabeza, (1.3, .7, .9))
for s in (1, -1): pesar(tubo('punta_p', [V((s * .015, CR.y - CY - .020, ZO + .098)), V((s * .038, CR.y - CY - .022, ZO + .118)), V((s * .060, CR.y - CY - .010, ZO + .112))], .010, 'ocre', False, 8, [.008, .014, .003]), cabeza)
lampara('l'); q = agarre('r'); tallo(q, 'baston', [(0, -.80), (.011, -.79), (.013, .10), (.015, .16), (0, .17)], 'madera', 'r'); fin(1.7, True, .065, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
