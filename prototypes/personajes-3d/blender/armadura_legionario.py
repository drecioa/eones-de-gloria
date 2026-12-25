# Viste al Legionario: loriga segmentada, túnica roja, casco gálico con cubrenuca y crin, gladio y escudo de teja.
from ropero import *
prenda('tunica', 'rojo', ZC, ZN, .008, .85, (.080, .08), 6); faldon('falda', 'rojo', ZT, ZR + .08, .070, 18, .014, .012); lamelar('loriga', 'placa', ZT - .03, ZH - .10, 6, .022, .010)
prenda('hombros', 'placa', ZH - .13, ZN - .03, .026, -.02, (.090, .10), 10, None, 'laton'); lazo_cinto('cuero_n', 'laton', 0, .044, .030)
for l in 'lr': hombrera('lamas', 'placa', l, 1.35, .22, 5, .036, 'laton', .012); sandalia(l)
for i in range(-2, 3): colgante(f'cingulum{i}', 'cuero_c', i * 9, 3.4, ZT - .03, ZR + .13, 1, .046, 'laton', .055)
sup = superficie('hombros')[0]
for s in (1, -1): medalla(ante(sup, s * .06, ZH - .075, .004), (0, -1, .2), .020, 'laton', rigido)
collar('focal', 'rojo', .062, .092, .020, .0); casco('hierro', .046, -.090, -.115, 50, .026, 'laton'); penacho((.45, .025, .018), .095, .028, -40, 110, 'laton'); cinta('frente', 'laton', ZO + .064, .016, .031)
def nuca(u, v): g = math.radians(mezcla(-70, 70, u)); r = 1 + .52 * v; return V((math.sin(g) * (CX + .024) * r, CR.y + math.cos(g) * (CY + .024) * r, ZO - .100 - .030 * v))
o = rejilla('cubrenuca', nuca, 24, 4, 'hierro'); grosor(o, .004); pesar(o, cabeza)
espada('r', .66, .031, 0, ('madera', .09), 'marfil', 'madera'); adarga('laca_r', 'laton', .30, 1.02, lambda x, y: abs(abs(x) - abs(y - .5) * .9) < .055 and abs(y - .5) > .13 or abs(x) > .88 or abs(y - .5) > .465 or abs(y - .5) < .02 and abs(x) > .3, 'oro', False, .11, 'laton')
fin(.6)
