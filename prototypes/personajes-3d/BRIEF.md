# Batalla con personajes 3D realistas

```text
QUESTION:   ¿Puede una batalla de cinco contra cinco con personajes 3D realistas, hechos con
            herramientas libres, verse y moverse lo bastante bien en el navegador (también en el
            móvil) como para sustituir a los medallones?
CORE VERB:  Ver a un personaje correr hasta su rival, atacarle y volver.
THROWAWAY:  sí. El juego no importa nada de esta carpeta.
TIMEBOX:    una sesión de trabajo por versión.
KEEP IF:    a Diego le convence el aspecto y en su móvil va a 50 cuadros por segundo o más.
KILL IF:    el aspecto no se acerca a lo que busca, o el móvil baja de 30 cuadros por segundo.
RESULT:     2026-12-23, figuras de formas simples: descartadas. Diego prefiere un estilo realista.
            2026-12-23, Aquiles realista visto de cerca: Diego no necesita verlo tan de cerca, sino
            a la distancia de una batalla.
            2026-12-24, batalla de cinco contra cinco: keep. A Diego le gusta el aspecto y en
            su móvil va entre 58 y 61 cuadros por segundo. La cámara queda siempre fija.
            2026-12-24, Juana de Arco como segundo personaje: keep, a Diego le gusta.
            2026-12-24, diez personajes distintos en una batalla completa: provisional. Falta la
            opinión de Diego y los cuadros por segundo en su móvil.
```

## Qué hay

- `modelos/`: diez personajes, cada uno con cuerpo, ropa, armas, esqueleto y animaciones propias de
  reposo, carrera, ataque y golpe. Unos 15.000 a 25.000 triángulos, para verse a distancia de batalla.
  Aquiles, Juana de Arco, Cleopatra, Thor y Merlín contra el Samurái, el Guerrero Jaguar, Medusa,
  Gengis Kan y Anubis. Merlín, Medusa y Gengis Kan atacan de lejos; los demás corren hasta el rival.
- `main.ts`: la escena de three.js, con los ajustes que se juzgan al principio.
- `blender/`: los programas que construyen los modelos. `construir.sh` los rehace desde cero.
  `sastre.py` tiene lo común; para un personaje nuevo hacen falta su ficha en `cuerpo.py`, su
  `armadura_<nombre>.py` (forma y colores), sus posturas en `animar.py` y su línea en `main.ts`.

`npm run prototipo` lo abre en local.

## De dónde sale cada cosa

| Parte | Origen | Licencia |
| --- | --- | --- |
| Cuerpo y esqueleto | MakeHuman, con MPFB 2 | CC0 |
| Piel, ojos, cejas, pestañas y pelo | MakeHuman 1.1.1 (paquete `makehuman-data` de Ubuntu) | CC0 en los modelos exportados; MakeHuman declara hoy CC0 todos sus recursos |
| Armaduras, capas, armas, estandarte, texturas y animaciones | Propias, en `blender/` | Del proyecto |

MPFB es GPL, pero solo se usa para construir: no se incluye aquí, y su licencia deja libre lo que se crea con él.

## Qué no hay

Reglas de combate (la barra de vida baja una cantidad fija y se rellena), sonido ni habilidades especiales.
