# Viste a Balduino IV: máscara de plata, velo blanco, corona, sobreveste blanca con la cruz de Jerusalén y espada.
from ropero import *
sup = caballero('blanco', 'blanco', 'oro', 9, -.10, 'dorado', 'cuero_b'); zc = ZH - .15; pot = lambda x, z, r: abs(x) < r * .16 and abs(z) < r or abs(z) < r * .16 and abs(x) < r or (abs(abs(z) - r * .92) < r * .10 and abs(x) < r * .36) or (abs(abs(x) - r * .92) < r * .10 and abs(z) < r * .36)
jeru = lambda x, z, zc, r: pot(x, z - zc, r) or any(abs(x - a * r * .58) < r * .055 and abs(z - zc - b * r * .58) < r * .20 or abs(z - zc - b * r * .58) < r * .055 and abs(x - a * r * .58) < r * .20 for a in (1, -1) for b in (1, -1))
divisa('sayo', 'oro', lambda x, z: jeru(x, z, zc, .105)); divisa('capa', 'oro', lambda x, z: jeru(x, z, ZH - .42, .19), 1)
concha('capucha', 'blanco', lambda g: ZO + (.060 if abs(g) < 40 else mezcla(.060, -.210, paso(40, 62, abs(g))) if abs(g) < 120 else -.210 - .06 * paso(120, 180, abs(g))), .020, .07); aureola('oro', 8, .046, .032, .066, .030, 'laca_r')
bm = trozo(lambda c: ZO - .16 < c.z < ZO + .10 and c.y < CR.y - .01, [lambda c: ZO - .135 - c.z, lambda c: c.y - (CR.y - .010), lambda c: c.z - ZO - .078, lambda c: 1 - ((abs(c.x) - .031) / .017) ** 2 - ((c.z - ZO) / .008) ** 2], .007, 12); pesar(objeto('mascara', bm, 'plata'), cabeza); pesar(tubo('boca_m', [ante(superficie('mascara')[0], x, ZO - .068 - 1.2 * x * x, .0003) for x in [mezcla(-.022, .022, i / 8) for i in range(9)]], .0018, 'obsidiana', False), cabeza)
for l in 'lr': aro('guante', l, 'lowerarm', 'hand', .60, 1.05, .014, 'cuero_b', 'oro', .020)
espada('r', .88, .030, 0, ('oro', .19), 'cuero_b', 'oro'); fin(1.9, True, extras=('Eyes', 'Eyelashes'))
