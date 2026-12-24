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
```

## Qué hay

- `modelos/aquiles.glb`: cuerpo, armadura, esqueleto y cinco animaciones (reposo, carrera, ataque,
  golpe y victoria). Unos 25.000 triángulos, pensado para verse a distancia de batalla.
- `main.ts`: la escena de three.js, con los ajustes que se juzgan al principio.
- `blender/`: los programas que construyen el modelo. `construir.sh` lo rehace desde cero.

`npm run prototipo` lo abre en local.

## De dónde sale cada cosa

| Parte | Origen | Licencia |
| --- | --- | --- |
| Cuerpo y esqueleto | MakeHuman, con MPFB 2 | CC0 |
| Piel, ojos, cejas, pestañas y pelo | MakeHuman 1.1.1 (paquete `makehuman-data` de Ubuntu) | CC0 en los modelos exportados; MakeHuman declara hoy CC0 todos sus recursos |
| Armadura, capa, lanza, escudo, texturas y animaciones | Propias, en `blender/` | Del proyecto |

MPFB es GPL, pero solo se usa para construir: no se incluye aquí, y su licencia deja libre lo que se crea con él.

## Qué no hay

Reglas de combate (la barra de vida baja una cantidad fija y se rellena), sonido, habilidades
especiales ni más personajes: los diez son el mismo Aquiles, con la tela azul en el equipo rival.
