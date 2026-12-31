# Créditos de los retratos

Retratos pintados de los héroes. Los generó Diego con una herramienta de inteligencia artificial a partir de descripciones escritas para el proyecto, y `scripts/retratar.py` sacó de cada uno el torso (`heroe.webp`) y el medallón (`heroe-medallon.webp`).

Todos los héroes tienen retrato. Al añadir un héroe, apúntalo también en `CON_RETRATO`, en `src/arte/medallon.ts`, cuando llegue el suyo.

Los doce barcos y el fondo de la batalla naval (`mar.webp`) tienen el mismo origen. De cada barco, `scripts/retratar.py` saca la pintura entera y un medallón con el barco completo. Un barco nuevo se apunta igual en `CON_RETRATO`.

Los fondos de los campos de tierra (`public/campos/`) tienen el mismo origen. De cada pintura, de 1920 × 1080, se guarda la franja de 480 píxeles de alto centrada en su horizonte.

El de Zmey Gorýnich (`zmey.webp`) es provisional: una imagen de su modelo (`scripts/modelos/zmey.py`) sobre un cielo en llamas. Se cambia cuando llegue su pintura.
