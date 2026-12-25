# Viste a Ricardo Corazón de León: corona sobre el almófar, sobreveste roja con leones de oro, capa y hacha de guerra.
from ropero import *
sup = caballero('rojo', 'rojo', 'oro', 10, -.04, 'cuero_c', 'cuero_c')
def leon(x, z): return (x / .055) ** 2 + (z / .017) ** 2 < 1 or math.hypot(x + .052, z - .014) < .019 or any(abs(x - a - .25 * z) < .006 and -.036 < z < 0 for a in (-.040, -.018, .020, .042)) or abs(z - .020 - .30 * (x - .050)) < .006 and .035 < x < .075
for i in range(3): z0 = ZH - .055 - .070 * i; divisa('sayo', 'oro', lambda x, z: leon(x, z - z0)); divisa('capa', 'oro', lambda x, z: leon(x * .62, (z - ZH + .30 + .19 * i) * .62), 1)
almofar(); aureola('oro', 8, .046, .030, .064, .026, 'laca_r'); barba((.30, .12, .040), lambda p: .040 + .6 * max(0, ZO - .080 - p.z), 5, .007); bigotes((.30, .12, .040), .034, 50)
for l in 'lr': hombrera('hombrera', 'placa', l, 1.15, .12, 2, .040, 'oro')
hacha('r', .52, .19, .30, 'placa', 'madera', False, .34, .10); fin(1.9, True, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
