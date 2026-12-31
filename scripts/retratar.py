# Uso: python3 scripts/retratar.py <carpeta con los <id>-retrato.png> public/retratos   (necesita Pillow)
# De cada retrato vertical saca dos archivos: <id>.webp, el torso para el detalle, y <id>-medallon.webp,
# la cabeza recortada en círculo con el aro del color de su papel, igual que los medallones dibujados.
import sys, glob, os, re
from PIL import Image, ImageDraw
COLOR_PAPEL = {'Apoyo': '#4f8fe6', 'Atacante': '#e05a4f', 'Tanque': '#9aa7b8', 'Control': '#a070d8', 'Sanadora': '#58b98a'}
TINTA = '#15131f'
# Centro del recorte (x, y) y su lado, en fracciones del ancho: un poco por debajo de los ojos, para que entren el mentón y los hombros.
# Solo para quien no encaja en el recorte normal.
RECORTE = {'anubis': (0.47, 0.37, 0.62), 'medusa': (0.44, 0.38, 0.62), 'odin': (0.5, 0.45, 0.62), 'tomoe': (0.52, 0.46, 0.62), 'atenea': (0.5, 0.46, 0.62),
           'isis': (0.47, 0.43, 0.62), 'gengis': (0.5, 0.48, 0.62), 'leonidas': (0.5, 0.45, 0.62), 'juana': (0.5, 0.43, 0.62), 'hefesto': (0.47, 0.44, 0.62),
           'mirmidon': (0.5, 0.44, 0.62), 'legionario': (0.5, 0.44, 0.62), 'cid': (0.5, 0.47, 0.62), 'momia': (0.52, 0.43, 0.62), 'arquero': (0.5, 0.42, 0.62),
           'templario': (0.5, 0.38, 0.62), 'jinete': (0.5, 0.47, 0.62), 'thor': (0.52, 0.38, 0.62), 'loki': (0.55, 0.37, 0.62), 'valquiria': (0.5, 0.42, 0.62),
           'ragnar': (0.47, 0.42, 0.62), 'amaterasu': (0.47, 0.5, 0.62), 'musashi': (0.52, 0.42, 0.62), 'samurai': (0.5, 0.5, 0.62), 'ninja': (0.5, 0.45, 0.62),
           'isabel': (0.5, 0.4, 0.62), 'capitan': (0.45, 0.42, 0.62), 'quijote': (0.46, 0.44, 0.62), 'lezo': (0.5, 0.42, 0.62), 'tercio': (0.5, 0.45, 0.62),
           'agustina': (0.52, 0.37, 0.62),
           # Los de tocado alto tienen la cara más abajo: con el recorte normal el medallón acababa en el mentón.
           'batu': (0.5, 0.44, 0.62), 'subotai': (0.52, 0.45, 0.62), 'khutulun': (0.5, 0.44, 0.62), 'chamana': (0.5, 0.54, 0.62),
           'moctezuma': (0.5, 0.53, 0.62), 'cuauhtemoc': (0.51, 0.53, 0.62), 'jaguar': (0.5, 0.53, 0.62), 'huitzilopochtli': (0.5, 0.53, 0.62),
           'quetzalcoatl': (0.5, 0.55, 0.62), 'tezcatlipoca': (0.5, 0.55, 0.62), 'zeus': (0.5, 0.42, 0.62),
           # Persia, China, Mesopotamia, Celtas y Piratas: coronas, tiaras y tricornios bajan la cara.
           'ciro': (0.5, 0.44, 0.62), 'jerjes': (0.5, 0.45, 0.62), 'inmortal': (0.5, 0.39, 0.62), 'rostam': (0.5, 0.43, 0.62), 'suntzu': (0.5, 0.36, 0.62),
           'guanyu': (0.5, 0.36, 0.62), 'wukong': (0.5, 0.37, 0.62), 'gilgamesh': (0.5, 0.42, 0.62),
           'enkidu': (0.5, 0.37, 0.62), 'hammurabi': (0.5, 0.44, 0.62), 'marduk': (0.5, 0.44, 0.62), 'boudica': (0.5, 0.36, 0.62), 'vercingetorix': (0.5, 0.38, 0.62),
           'cuchulainn': (0.5, 0.39, 0.62), 'chingshih': (0.5, 0.37, 0.62), 'barbanegra': (0.5, 0.45, 0.62), 'bonny': (0.5, 0.4, 0.62),
           'grace': (0.5, 0.43, 0.62), 'matasanos': (0.5, 0.36, 0.62), 'anahita': (0.5, 0.41, 0.62),
           'artemisia': (0.47, 0.4, 0.62), 'mulan': (0.5, 0.43, 0.62), 'nuwa': (0.5, 0.39, 0.62), 'terracota': (0.48, 0.4, 0.62), 'enheduanna': (0.47, 0.4, 0.62), 'merlin': (0.47, 0.4, 0.62), 'morrigan': (0.5, 0.4, 0.62), 'druida': (0.5, 0.39, 0.62), 'drake': (0.46, 0.43, 0.62),
           # Cruzados, Alemania, Bizantinos y Rusia: coronas, cascos de pincho, tricornios y penachos.
           'hospitalario': (0.5, 0.4, 0.62), 'guillermo': (0.5, 0.42, 0.62), 'federico': (0.5, 0.4, 0.62), 'teutonico': (0.5, 0.4, 0.62), 'belisario': (0.5, 0.4, 0.62), 'justiniano': (0.5, 0.4, 0.62), 'teodora': (0.5, 0.4, 0.62), 'ivan': (0.5, 0.42, 0.62), 'pedro': (0.5, 0.4, 0.62), 'catalina': (0.5, 0.38, 0.62), 'varego': (0.5, 0.37, 0.62), 'ilia': (0.5, 0.37, 0.62),
           'balduino': (0.49, 0.41, 0.66), 'godofredo': (0.52, 0.38, 0.62), 'molay': (0.5, 0.37, 0.66), 'ricardo': (0.5, 0.38, 0.66), 'bismarck': (0.47, 0.4, 0.66), 'baronrojo': (0.47, 0.43, 0.62), 'hildegarda': (0.5, 0.42, 0.62), 'constantino': (0.44, 0.43, 0.62), 'ana': (0.46, 0.36, 0.62), 'nevski': (0.5, 0.38, 0.66), 'rasputin': (0.52, 0.43, 0.62),
           # Estados Unidos, Francia, Inglaterra, Otomanos y Al-Ándalus: con el recorte normal el medallón acababa en el mentón.
           'eisenhower': (0.5, 0.41, 0.62), 'tubman': (0.5, 0.41, 0.62), 'rosie': (0.5, 0.41, 0.62), 'macarthur': (0.5, 0.41, 0.62), 'luis': (0.5, 0.41, 0.62), 'tudor': (0.5, 0.41, 0.62), 'averroes': (0.5, 0.41, 0.62), 'carlomagno': (0.5, 0.41, 0.62), 'nightingale': (0.5, 0.41, 0.62), 'wallada': (0.5, 0.41, 0.62), 'sherman': (0.5, 0.41, 0.62), 'enrique': (0.5, 0.41, 0.62), 'soliman': (0.5, 0.41, 0.62), 'mehmed': (0.5, 0.41, 0.62), 'abderraman': (0.5, 0.41, 0.62), 'lincoln': (0.5, 0.41, 0.62), 'grant': (0.5, 0.39, 0.62), 'brigada': (0.5, 0.39, 0.62), 'patton': (0.5, 0.39, 0.62), 'marine': (0.5, 0.39, 0.62), 'richelieu': (0.5, 0.39, 0.62), 'dartagnan': (0.5, 0.39, 0.62), 'napoleon': (0.5, 0.39, 0.62), 'nelson': (0.5, 0.39, 0.62), 'wellington': (0.5, 0.39, 0.62), 'jenizaro': (0.5, 0.39, 0.62), 'almanzor': (0.5, 0.39, 0.62), 'tariq': (0.5, 0.39, 0.62), 'derviche': (0.5, 0.39, 0.62), 'barbarroja': (0.5, 0.43, 0.62)}
RECORTE['zmey'] = (0.49, 0.86, 0.72)  # la cabeza coronada
aqui = os.path.dirname(os.path.abspath(__file__))
leer = lambda f: re.findall(r"\w\('(\w+)', '[^']*', '[^']*', '(\w+)'", open(os.path.join(aqui, '../src/reglas', f), encoding='utf-8').read())
BARCOS = dict(leer('barcos.ts'))
PAPEL = {**dict(leer('heroes.ts')), **BARCOS, 'zmey': 'Tanque'}
T, S = 256, 4
N = T * S
k = N / 100
for f in sorted(glob.glob(sys.argv[1] + '/*-retrato.png')):
    id = os.path.basename(f)[:-len('-retrato.png')]
    im = Image.open(f).convert('RGB')
    w = im.width
    im.resize((512, round(512 * im.height / w)), Image.LANCZOS).save(os.path.join(sys.argv[2], id + '.webp'), quality=85)
    cx, cy, lado = RECORTE.get(id, (0.5, 0.56, 1) if id in BARCOS else (0.5, 0.33, 0.6))  # el barco entero, no una cabeza
    x, y, l = (cx - lado / 2) * w, max(0, (cy - lado / 2) * w), lado * w
    cara = im.resize((round(84 * k), round(84 * k)), Image.LANCZOS, box=(x, y, x + l, y + l))
    m = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(m)
    d.ellipse([1 * k, 1 * k, 99 * k, 99 * k], fill=TINTA)
    d.ellipse([3 * k, 3 * k, 97 * k, 97 * k], fill=COLOR_PAPEL[PAPEL[id]])
    d.ellipse([7 * k, 7 * k, 93 * k, 93 * k], fill=TINTA)
    mascara = Image.new('L', cara.size, 0)
    ImageDraw.Draw(mascara).ellipse([1 * k, 1 * k, 83 * k, 83 * k], fill=255)
    m.paste(cara, (round(8 * k), round(8 * k)), mascara)
    m.resize((T, T), Image.LANCZOS).save(os.path.join(sys.argv[2], id + '-medallon.webp'), quality=88)
