# Personaje 3D realista

```text
QUESTION:   ¿Puede un personaje 3D realista, hecho por nosotros con herramientas libres, verse lo
            bastante bien en el navegador (también en el móvil) como para sustituir a los medallones?
CORE VERB:  Ver a Aquiles de cerca y en acción.
THROWAWAY:  sí. El juego no importa nada de esta carpeta.
TIMEBOX:    una sesión de trabajo.
KEEP IF:    a Diego le convence el aspecto y en su móvil va a 50 cuadros por segundo o más.
KILL IF:    el aspecto no se acerca a lo que busca, o el móvil baja de 30 cuadros por segundo.
RESULT:     2026-12-23, primera versión con figuras de formas simples: descartada. Diego prefiere un
            estilo realista.
            2026-12-23, Aquiles realista: provisional. Funciona en Chromium en tamaño de ordenador y
            de móvil. Falta la opinión de Diego y la prueba en su teléfono.
```

## Qué hay

- `modelos/aquiles.glb`: cuerpo, armadura, esqueleto y cuatro animaciones (reposo, ataque, golpe y victoria).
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

Reglas de combate, barras de vida, sonido ni más personajes. Para una batalla de diez harían falta
versiones más ligeras del modelo: cada personaje tiene ahora unos 67.000 triángulos.
