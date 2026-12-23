# Personajes 3D

```text
QUESTION:   ¿Pueden unos personajes 3D propios, construidos y animados por código con three.js,
            verse y moverse lo bastante bien en el navegador (también en el móvil) como para
            sustituir a los medallones en la batalla?
CORE VERB:  Elegir un personaje y verlo atacar a su rival.
THROWAWAY:  sí. El juego no importa nada de esta carpeta.
TIMEBOX:    una sesión de trabajo.
KEEP IF:    Diego reconoce a cada personaje sin leer su nombre, el ataque se entiende de un
            vistazo y en su móvil la escena va a 50 cuadros por segundo o más.
KILL IF:    los personajes solo se distinguen por el nombre, o el móvil baja de 30 cuadros por
            segundo con solo cuatro personajes en pantalla.
RESULT:     2026-12-23 provisional. Funciona en Chromium de escritorio y en tamaño de móvil
            (tocar, atacar, celebrar, girar la cámara) sin errores. Falta que Diego lo pruebe
            en su teléfono y diga si el aspecto le convence.
```

## Qué hay

- Cuatro personajes: Aquiles, Medusa, Julio César y Cleopatra. Están hechos solo con cápsulas,
  esferas, cilindros y cajas de three.js, sin ningún modelo ni textura de terceros.
- Animaciones por código: reposo, ataque con carrera, golpe recibido y celebración.
- Arriba a la derecha se ven los valores que se juzgan: cuadros por segundo, llamadas de
  dibujo, triángulos y densidad de píxeles. Los ajustes están al principio de `main.ts` y
  de `figuras.ts`.

## Cómo se abre

`npm run prototipo` y abrir la dirección que imprime.

## Qué no hay

Reglas de combate, barras de vida, sonido, habilidades especiales ni los otros diez personajes.
Si el resultado es «seguir», toca decidir entre este estilo por código y modelos hechos en
Blender con esqueleto (glTF), y rehacerlo dentro del juego; no copiar esta carpeta.
