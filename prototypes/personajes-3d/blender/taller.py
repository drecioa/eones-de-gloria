# Carpeta de trabajo, fuera del repositorio: ahí van las descargas y los archivos intermedios.
import os
TALLER = os.environ.get('TALLER', '/tmp/taller-aquiles')
PERSONAJE = os.environ.get('PERSONAJE', 'aquiles')
OBRA = f'{TALLER}/w/{PERSONAJE}'
