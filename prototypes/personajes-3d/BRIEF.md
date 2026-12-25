# Batalla con personajes 3D realistas

```text
QUESTION:   ¿Puede una batalla real, con las reglas, habilidades y efectos del juego,
            de cinco contra cinco con personajes 3D realistas, o entre dos flotas, hechos con
            herramientas libres, verse y moverse lo bastante bien en el navegador (también en el
            móvil) como para sustituir a los medallones?
CORE VERB:  Elegir una habilidad y un objetivo, y ver cómo se resuelve.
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
            2026-12-24, diez personajes distintos en una batalla completa: keep. A Diego le gustan;
            pidió pulir algunos modelos, como Cleopatra, y algunas animaciones.
            2026-12-24, batalla con las reglas del juego, todas las habilidades y partículas:
            keep («Perfecto»). Pidió revisar los movimientos y las capas, y más personajes.
            2026-12-24, capas con física, movimientos rehechos, seis personajes nuevos y elección de
            equipos: keep, y 60 cuadros por segundo estables en su móvil. Pidió corregir los brazos al
            correr y la caída de las capas, y seguir hasta la mitad de los 108 héroes.
            2026-12-25, brazos y capas corregidos y cincuenta y cuatro personajes: keep («Muy
            bien»). Pidió hacer los que faltaban hasta completar el roster.
            2026-12-25, los ciento treinta y ocho héroes del juego: keep («Perfecto»). Pidió los
            modelos y animaciones de las batallas navales.
            2026-12-25, batallas navales con los doce barcos: provisional. Falta la opinión de Diego y
            los cuadros por segundo en su móvil.
```

## Qué hay

- `modelos/`: los ciento treinta y ocho héroes del juego, cada uno con cuerpo, ropa, armas, esqueleto y animaciones propias:
  reposo, carrera, ataque, golpe, aturdido, derrota, victoria y una por habilidad especial, que se
  llama como el id de la habilidad. Unos 14.000 a 50.000 triángulos, para verse a distancia de batalla.
- Y los doce barcos: casco horneado y una malla aparte con velas y banderas, que mueve el viento en la
  tarjeta gráfica. Los remos y los cañones los pone `nave.ts` donde dicen los datos de cada modelo. Unos
  17.000 a 21.000 triángulos.
- `main.ts`: carga, turnos y mandos. La batalla la resuelve `src/reglas/combate.ts`, sin cambios.
- `poderes.ts`: lo que se ve en cada habilidad y en cada suceso de las reglas.
- `naval.ts`: lo mismo para los barcos: ataques, habilidades, definitivas y refuerzos.
- `combatiente.ts`: lo común a personajes y barcos: vida, barras, efectos y números.
- `luchador.ts`: un personaje en el campo: animaciones, carrera y estados.
- `nave.ts`: un barco en el mar: flota, rema, dispara, embiste, arde y se hunde.
- `mar.ts`: olas, cielo y la espuma que dejan los barcos.
- `capa.ts`: la física de las capas. Cuelgan de tres filas de huesos que `animar.py` no toca.
- `efectos.ts`: partículas, estelas, rayos, proyectiles y dibujos del suelo.
- `escenario.ts` y `tiempo.ts`: el templo y el mar con la cámara fija, y el reloj del que cuelga todo.
- `public/sonidos`: enlace a los sonidos del juego, que son los mismos (`src/sonido.ts`).
- `blender/`: los programas que construyen los modelos. `construir.sh` los rehace desde cero.
  `sastre.py` tiene las telas, las capas y las formas sueltas, y `ropero.py`, prendas, cascos, armas y escudos enteros. Para un personaje nuevo hacen falta su ficha en `cuerpo.py`, su
  `armadura_<nombre>.py` (forma y colores), su arma en `PUNTA`, `ESTILOS` y `GESTOS` de `animar.py`, su línea en `FICHAS` de `main.ts` y sus habilidades en `poderes.ts`.

  Los barcos salen de `barcos.py`, una función por barco, con las piezas de `astillero.py`; `velamen.py`
  pinta velas y banderas. `formas.py` y `nodos.py` los comparten con los personajes.
- `recorrido.json` y `recorrido-mar.json`: pruebas para `web-game-playtest`, en tierra y en el mar.

`npm run prototipo` lo abre en local. Con `#mar` al final de la dirección se abre en las batallas navales.

## De dónde sale cada cosa

| Parte | Origen | Licencia |
| --- | --- | --- |
| Cuerpo y esqueleto | MakeHuman, con MPFB 2 | CC0 |
| Piel, ojos, cejas, pestañas y pelo | MakeHuman 1.1.1 (paquete `makehuman-data` de Ubuntu) | CC0 en los modelos exportados; MakeHuman declara hoy CC0 todos sus recursos |
| Barcos, mar y sus efectos | Propios. Los emblemas de las velas y el cielo salen de los retratos del juego (`public/retratos/`) | Los de esos retratos |
| Armaduras, capas, armas, estandarte, texturas y animaciones | Propias, en `blender/` | Del proyecto |

MPFB es GPL, pero solo se usa para construir: no se incluye aquí, y su licencia deja libre lo que se crea con él.

## Qué no hay

Las habilidades pasivas funcionan, porque van en las reglas, pero no se explican en pantalla. Tampoco
hay pausa, los equipos elegidos no se guardan y todos van a nivel 35 con 4 estrellas y grado 4. Los barcos
aún no tienen ilustraciones de sus habilidades en el juego: sus botones llevan el nombre.
