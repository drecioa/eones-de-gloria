"""Rehace public/sonidos/ a partir de grabaciones de Freesound: las descarga, las recorta, las iguala de volumen y escribe los créditos.

Uso: python3 scripts/sonidos.py [nombre…]   (sin nombres, todos; hacen falta ffmpeg y numpy)

El catálogo da a cada sonido sus tomas: el juego elige una al azar y no repite la anterior. Una toma es el número de la grabación
en Freesound y, si solo vale un trozo, el segundo en que empieza: '652035@2.4'. Solo valen licencias CC0 y Atribución (CC BY).
"""
import html, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SALIDA, CACHE, HZ = os.path.join(RAIZ, 'public/sonidos'), '/tmp/freesound', 44100

# nombre: (segundos como mucho, volumen de la parte más fuerte en dBFS, tomas)
EFECTOS = {
    # Armas: el vuelo y el impacto van aparte, y el impacto depende de con qué se pega y contra qué.
    'vuelo': (.5, -20, '367182 507466 761175 525166 876166'),
    'vuelo-pesado': (.8, -18, '475135 730774 60028'),
    'corte': (.8, -13, '718259 411122 492254 492240'),
    'estocada': (.6, -13, '435238 270478 395373 179222'),
    'contundente': (.6, -12, '791953 868718 490769 828412'),
    'hachazo': (.6, -12, '442536 386223 147290'),
    'martillo': (1.3, -14, '270588 270589 386130 784157'),
    'acero': (.9, -16, '326868 364530 275159 180828 223632 616492'),
    'escudo': (.8, -13, '319590 812518 641896 641895'),
    'arco': (.6, -15, '65734 443819 443832 649334'),
    'flecha': (.5, -13, '387478 387479 708223 321799'),
    'flechas': (1.6, -16, '391444 50773 222608'),
    'kunai': (.4, -15, '515625 802449'),
    'mosquete': (1.6, -11, '244345 648755 128980 347647 648754'),
    'pistola': (1.2, -11, '881368 740897 683186 330634'),
    'rafaga': (1.3, -12, '482122 482121 342184 165393'),
    'canon': (2.2, -10, '184651 388200 370274 621003'),
    'explosion': (2.4, -11, '182429 398283 516914 332628'),
    'critico': (1.5, -11, '377303 879272 882994'),
    'remache': (.7, -15, '466716 118726'),
    'sierra': (1.3, -16, '135859 850179'),
    'mordisco': (.8, -13, '400174 445987'),
    # Elementos y magia.
    'magia': (1.4, -15, '442774 879914 876167'),
    'rayo': (1.2, -14, '853286 136542 535952'),
    'trueno': (3, -12, '188767 810746 810172 475094'),
    'fuego': (1.5, -14, '649361 442872 539972 563536'),
    'agua': (1.6, -15, '469608 442773 572006 811439'),
    'viento': (2, -17, '738085 569109 688085'),
    'oscuro': (1.6, -16, '855451 714563 442825'),
    'luz': (2.2, -18, '868618 587603 853303'),
    'veneno': (1, -17, '773909 202094'),
    'serpiente': (1.1, -18, '41531 343927 541656'),
    'sangre': (.8, -16, '641046 55234 135464'),
    'piedra': (1.6, -14, '539178 513694 729214 424997'),
    'ceramica': (1.5, -13, '186363@2.7 399080@2.9 186363@10.5'),
    'hielo': (1.6, -14, '422633 764657 422621'),
    # Voces.
    'esfuerzo-h': (.9, -16, '695378 695380 695379 695381 695383 695382 464485'),
    'esfuerzo-m': (.8, -16, '242623 242622 464675 740788'),
    'dolor-h': (.9, -16, '641689 135855 413186 129346'),
    'dolor-m': (.8, -16, '203976 585605 360857'),
    'muerte-h': (1.6, -14, '695385 695389 695388 695387 417539 795690'),
    'muerte-m': (1.5, -16, '449702 219646 235592'),
    'grito-h': (1.8, -14, '521832 695376 323084 528839'),
    'grito-m': (1.7, -15, '740788 509882 697545'),
    'tropa': (3, -16, '763823 243798'),
    'risa': (2.6, -16, '134720 591686'),
    'susurro': (1.8, -20, '447092 856169'),
    'momia': (1.5, -16, '454836 555420 346626 796670'),
    # Animales.
    'rugido': (2.4, -13, '571287 664379 394830'),
    'toro': (2, -14, '213839 411758'),
    'lobo': (3, -17, '399186'),
    'cuervo': (1.2, -16, '361470 813115 855096'),
    'aguila': (1.8, -17, '868090 868089'),
    'alas': (1.2, -16, '389633 389634 561009'),
    'galope': (2.6, -15, '175356 321956'),
    'relincho': (2, -17, '419231 322445 269571 321957'),
    # Instrumentos: la firma de cada pueblo.
    'cuerno': (3, -17, '539956 392180'),
    'shofar': (2.6, -18, '479310 435895'),
    'trompetas': (3, -18, '26198 198874 49477'),
    'corneta': (2.6, -18, '194625 194625@1.1'),
    'tambor': (1.6, -12, '82712 203344 186663 345636'),
    'davul': (2.6, -14, '347479 347488'),
    'redoble': (2, -17, '77305 667762 256665'),
    'marco': (2.4, -15, '387716 837231'),
    'gong': (3.4, -16, '710557 537206'),
    'campana': (3.4, -17, '378799 120833 569356'),
    'arpa': (2.6, -19, '372488 415477 164768'),
    'citara': (2.8, -18, '518418 175672 666269'),
    'laud': (2.2, -18, '550882 172683 328871'),
    'duduk': (2.8, -20, '479213 260873'),
    'gaita': (2.8, -19, '588640 32878'),
    'coro': (3.2, -19, '608892 274121'),
    'sistro': (1.4, -19, '348075 692067'),
    'garganta': (3, -18, '240916 244155'),
    'silbato-muerte': (2.2, -19, '652035 652035@6 652035@14'),
    # Cosas.
    'desenvainar': (1.3, -17, '788532 218479 107589 770035'),
    'dados': (1.4, -15, '629982 94031'),
    'pergamino': (1.4, -18, '447931 434476 321114'),
    'monedas': (1.2, -18, '565700 565699 853714'),
    'cadenas': (1.6, -17, '167912 405417 871033'),
    'silbato': (1.3, -19, '78508 815647'),
    'contramaestre': (1.8, -20, '266159 178028'),
    'silbido': (.8, -17, '774638 486971'),
    'marcha': (2.6, -15, '240732 393018'),
    'tanque': (2.6, -15, '849062 329800'),
    'avion': (3.2, -13, '648720@3.7'),
    'corazon': (1.4, -15, '610417 74829'),
    'humo': (1.1, -17, '332602 643876 714257'),
    'caida': (1.1, -13, '504626 346695 739009 160742'),
    'pasos': (.28, -23, '319224@0.6 319224@1.4 319224@2.2 530589@1.5 530589@2.8'),
    # Mar.
    'madera': (1.8, -12, '794523 178658 569694'),
    'crujido': (2.6, -18, '128659'),
    'chapoteo': (1.6, -15, '442773 676380 469608'),
    'remos': (2.2, -16, '702386 480840 467594'),
    # Lo que ganan y pierden los personajes.
    'cura': (1.8, -19, '562292 876169 878621'),
    'revive': (3.2, -17, '880764 853303'),
    'mejora': (1.6, -20, '880759 683185'),
    'perjuicio': (1.4, -19, '211641 177852 742835'),
    'burbuja': (1.8, -19, '880762 531096'),
    'mareo': (1.6, -22, '758149'),
    'lentitud': (1.7, -18, '123437 177852'),
    # Menús.
    'ui-toque': (.12, -22, '878238 421929'),
    'ui-carta': (.6, -17, '240776 84322 571577'),
    'ui-sobre': (.9, -17, '342541'),
    'ui-monedas': (.8, -19, '270410 853714'),
    'ui-mejora': (2.4, -19, '442943 878598'),
    'ui-equipar': (1.1, -17, '512134 872681 843997'),
    'victoria': (4.5, -15, '470083'),
    'derrota': (5.5, -17, '516652'),
}
# Ambiente de cada campo: un trozo que se repite sin costura.
AMBIENTES = {
    'amb-templo': '539790@12', 'amb-castillo': '690228@24', 'amb-desierto': '645305@12', 'amb-estepa': '620099@24',
    'amb-nieve': '608281@24', 'amb-selva': '68065@12', 'amb-jardin': '333986@10', 'amb-frente': '320788@24', 'amb-mar': '93678@24', 'amb-cielo': '117611@6',
}
# Música: hasta cien segundos de cada pieza.
MUSICA = {
    'mus-menu-1': '510955', 'mus-menu-2': '689177', 'mus-epica-1': '250856', 'mus-epica-2': '510953', 'mus-epica-3': '698759', 'mus-norte': '723857',
    'mus-oriente-1': '561075', 'mus-oriente-2': '634648', 'mus-desierto': '415806', 'mus-estepa': '271383', 'mus-selva': '595750',
    'mus-frente-1': '559485', 'mus-frente-2': '521374', 'mus-mar': '659441',
}


def curl(url, *mas):
    return subprocess.run(['curl', '-sfL', '--retry', '3', '--max-time', '100', url, *mas], capture_output=True).stdout.decode('utf8', 'ignore')


def ficha(n):
    """Baja la grabación, si falta, y dice de quién es."""
    os.makedirs(CACHE, exist_ok=True)
    pagina, audio = f'{CACHE}/{n}.html', f'{CACHE}/{n}.mp3'
    if not os.path.exists(pagina):
        texto = curl(f'https://freesound.org/s/{n}/')
        if 'data-mp3' not in texto:
            sys.exit(f'Freesound no da la grabación {n}')
        open(pagina, 'w').write(texto)
    s = open(pagina).read()
    if not os.path.exists(audio):
        curl(re.search(r'data-mp3="([^"]+)"', s)[1].replace('-lq', '-hq'), '-o', audio + '.parte')
        os.rename(audio + '.parte', audio)
    licencia = re.search(r'creativecommons\.org/(licenses|publicdomain)/([a-z-]+)/([\d.]+)', s)
    if not licencia or licencia[2] not in ('zero', 'by'):
        sys.exit(f'La grabación {n} no es CC0 ni CC BY')
    autor = re.search(r'href="/people/([^/"]+)/sounds/%s/' % n, s)[1]
    return {'n': n, 'titulo': html.unescape(re.search(r'data-title="([^"]*)"', s)[1]), 'autor': html.unescape(autor),
            'licencia': 'CC0' if licencia[2] == 'zero' else f'CC BY {licencia[3]}', 'enlace': f'https://creativecommons.org/{licencia[1]}/{licencia[2]}/{licencia[3]}/'}


def leer(toma, canales, dura=None):
    n, _, desde = toma.partition('@')
    orden = ['ffmpeg', '-v', 'error', '-ss', desde or '0', *(['-t', str(dura)] if dura else []), '-i', f'{CACHE}/{n}.mp3', '-ac', str(canales), '-ar', str(HZ), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(orden, capture_output=True, check=True).stdout, np.float32).reshape(-1, canales).copy()


def fuerza(x, ventana=.1):
    """Volumen eficaz de cada trozo de `ventana` segundos."""
    k = max(1, int(HZ * ventana))
    x = np.concatenate([x, np.zeros((max(0, k - len(x)), x.shape[1]))])
    suma = np.cumsum(np.concatenate([[0], (x ** 2).mean(1)]))
    return np.sqrt((suma[k:] - suma[:-k]) / k)


def topar(x):
    """Redondea los picos por encima de 0,6 en vez de cortarlos."""
    a = np.abs(x)
    return np.where(a > .6, np.sign(x) * (.6 + .25 * np.tanh((a - .6) / .25)), x)


def escribir(x, nombre, *calidad):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(HZ), '-ac', str(x.shape[1]), '-i', '-', *calidad, f'{SALIDA}/{nombre}.mp3'],
                   input=x.astype(np.float32).tobytes(), check=True)


def efecto(nombre, i, toma, tope, vol):
    x = leer(toma, 1)
    x -= x.mean()
    # El sonido empieza donde sube de golpe y acaba donde ya no se oye.
    env = fuerza(x, .004)
    empieza = np.flatnonzero(env > env.max() * .06)[0]
    x = x[max(0, empieza - 90):np.flatnonzero(env > env.max() * .012)[-1] + int(HZ * .05)][:int(HZ * tope)]
    cola = min(len(x), max(int(HZ * .04), int(len(x) * .3)))
    x[-cola:] *= np.linspace(1, 0, cola)[:, None] ** 1.5
    x *= 10 ** (vol / 20) / fuerza(x, min(.1, len(x) / HZ)).max()
    escribir(topar(x), f'{nombre}-{i}', '-q:a', '5')


def ambiente(nombre, toma, dura=16, cruce=2.5):
    x = leer(toma, 2, dura + cruce)
    k = int(HZ * cruce)
    sube = np.sqrt(np.linspace(0, 1, k))[:, None]
    x[:k] = x[:k] * sube + x[-k:] * sube[::-1]  # el final se funde con el principio: el bucle no tiene costura
    x = x[:-k] * 10 ** (-24 / 20) / np.sqrt((x ** 2).mean())
    escribir(topar(x), nombre, '-b:a', '80k')


def musica(nombre, toma, dura=100):
    x = leer(toma, 2, dura)
    f = fuerza(x, 1)
    x *= 10 ** (-17 / 20) / np.sqrt((f[f > f.max() * .1] ** 2).mean())
    n, sale = int(HZ * .05), int(HZ * 2.5)
    x[:n] *= np.linspace(0, 1, n)[:, None]
    x[-sale:] *= np.linspace(1, 0, sale)[:, None]
    escribir(topar(x), nombre, '-b:a', '96k')


def main(elegidos):
    tomas = {nombre: t.split() for nombre, (_, _, t) in EFECTOS.items()} | {k: [v] for k, v in (AMBIENTES | MUSICA).items()}
    numeros = sorted({t.partition('@')[0] for ts in tomas.values() for t in ts}, key=int)
    with ThreadPoolExecutor(8) as hilos:
        fichas = {f['n']: f for f in hilos.map(ficha, numeros)}
    trabajos = [(efecto, n, i, t, tope, vol) for n, (tope, vol, _) in EFECTOS.items() for i, t in enumerate(tomas[n], 1)]
    trabajos += [(ambiente, *par) for par in AMBIENTES.items()] + [(musica, *par) for par in MUSICA.items()]
    os.makedirs(SALIDA, exist_ok=True)
    if not elegidos:
        for viejo in os.listdir(SALIDA):
            if viejo.endswith('.mp3'):
                os.remove(f'{SALIDA}/{viejo}')
    with ThreadPoolExecutor(4) as hilos:
        list(hilos.map(lambda t: t[0](*t[1:]), [t for t in trabajos if not elegidos or t[1] in elegidos]))
    with open(f'{RAIZ}/src/tomas.json', 'w') as f:
        json.dump({n: len(tomas[n]) for n in EFECTOS}, f, indent=1)
        f.write('\n')
    with open(f'{SALIDA}/CREDITOS.md', 'w') as f:
        f.write('# Créditos de los sonidos\n\nGrabaciones y músicas de [Freesound](https://freesound.org/). Todas están modificadas: recortadas, igualadas de volumen y '
                'convertidas a MP3 a partir de la vista previa de alta calidad de cada sonido. Esta lista la escribe `scripts/sonidos.py`.\n\n'
                '| Se usa en | Sonido original | Autor | Licencia |\n| --- | --- | --- | --- |\n')
        for n in numeros:
            x, usos = fichas[n], ', '.join(k for k, ts in tomas.items() if any(t.partition('@')[0] == n for t in ts))
            titulo = re.sub(r'([\[\]|])', r'\\\1', x['titulo'])
            f.write(f"| {usos} | [{titulo}](https://freesound.org/people/{x['autor']}/sounds/{n}/) | {x['autor']} | [{x['licencia']}]({x['enlace']}) |\n")


if __name__ == '__main__':
    main(set(sys.argv[1:]))
