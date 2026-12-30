# Carpeta de trabajo, fuera del repositorio: ahí van las descargas y los archivos intermedios.
import os
TALLER = os.environ.get('TALLER', '/tmp/taller-aquiles')
PERSONAJE = os.environ.get('PERSONAJE', 'aquiles')
OBRA = f'{TALLER}/w/{PERSONAJE}'
# Los de falda hasta los pies: la tela cae más suelta (sastre.py) y al correr levantan menos las piernas (animar.py).
TUNICA = PERSONAJE in ('cleopatra', 'merlin', 'medusa', 'zeus', 'atenea', 'isis', 'amaterasu', 'isabel', 'agustina', 'druida', 'morrigan',
    'dama', 'chamana', 'ciro', 'jerjes', 'anahita', 'nuwa', 'hammurabi', 'enheduanna', 'ishtar', 'balduino', 'hildegarda', 'justiniano', 'teodora', 'ana', 'ivan', 'catalina', 'rasputin', 'tubman', 'richelieu', 'tudor', 'nightingale', 'soliman', 'derviche', 'abderraman', 'wallada', 'averroes')
