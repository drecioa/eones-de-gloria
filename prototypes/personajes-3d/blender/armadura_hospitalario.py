# Viste al Hospitalario: sobreveste negra con la cruz de Malta blanca, capelina con pluma, cuenco de remedios y maza.
from ropero import *
sup = caballero('negro', 'negro', 'plata', 12, -.05, 'cuero_n', 'cuero_n')
def malta(x, z, r): x, z = abs(x), abs(z); a, b = max(x, z), min(x, z); return .004 * r / .1 < a < r and b < .10 * r * .1 + .42 * a and (a < .72 * r or b > (a - .72 * r) * 1.35)
divisa('sayo', 'blanco', lambda x, z: malta(x, z - ZH + .15, .092)); divisa('capa', 'blanco', lambda x, z: malta(x, z - ZH + .43, .19), 1); almofar(); casco('placa', .060, .020, -.03, 80, .026, 'plata'); ala('placa', .055, lambda a: -.022, 'plata', .026, .056); pesar(tubo('cresta', [V((0, CR.y - (CY + .030) * math.cos(a), CR.z + (CZ + .030) * math.sin(a))) for a in [math.pi * i / 20 for i in range(3, 18)]], .007, 'plata', False), cabeza)
pelaje('pluma', [(V((0, CR.y + CY * .55, CR.z + CZ * .80)), V((random.uniform(-.25, .25), random.uniform(.3, 1), random.uniform(.6, 1.2)))) for _ in range(190)], (.74, .73, .70), .24, cabeza, .012, .16)
for l in 'lr': hombrera('hombrera', 'placa', l, 1.2, .16, 3, .040, 'plata'); cupula('rodillera_' + l, H['calf_' + l] + V((0, -.020, 0)), V((0, -1, 0)), (.058, .068, .052), 1.4, 'placa', rodilla(l))
barba_corta((.14, .085, .045)); maza('r', .46, 'placa', 'cuero_n'); cuenco('l', 'plata', .070, 'laca_v'); fin(1.9, True, .05, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
