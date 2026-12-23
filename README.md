# Eones de Gloria

Juego de navegador de batallas por turnos entre héroes de la historia y de los mitos. Esta es la versión piloto: una campaña de 14 batallas de 5 contra 5 con 33 héroes y tropas.

## Cómo se juega

- Cada héroe tiene una barra de turno que se llena según su velocidad. Cuando le toca a uno de los tuyos, elige un enemigo y usa el ataque básico o una habilidad especial. Todos tienen al menos una especial y una pasiva, y algunos tienen dos.
- Al elegir equipo, toca una casilla y después un personaje para ponerlo ahí; si ya estaba en otra, se cambian el sitio. Tocar la casilla marcada la vacía. La primera es la del líder.
- Teclado: flechas izquierda y derecha para cambiar de objetivo, `1` para el básico, y `2` y `3` para las especiales.
- El botón Auto juega por ti con la misma regla que usa el enemigo, y x2 dobla la velocidad.
- Desde el nivel 3 los héroes tienen protección: una barra clara sobre la de vida que recibe el daño primero. Cada segmento de las barras vale 250 puntos.
- Los héroes suben hasta el nivel 10, uno por victoria. Los enemigos de la campaña van del nivel 1 al 10.
- Además del bando, cada héroe tiene etiquetas de época o pueblo: Antigüedad, Grecia, Imperio Romano, Egipto, Edad Media, Nórdicos y Japón. Varias habilidades dan algo más a los aliados que comparten etiqueta, así que conviene juntarlos.
- Efectos de estado: Provoca, Égida, Furia (más daño) y Sigilo (no se le puede elegir mientras quede un compañero a la vista) ayudan a quien los lleva; Aturdido, Veneno, Brecha y Marca (recibe más daño) le perjudican.
- Hefesto, el Mirmidón, Adriano y el Legionario recuperan o aumentan la protección. Las curaciones nunca la reponen.
- Mantén pulsado un botón de habilidad o un héroe para leer qué hace la habilidad o qué efectos de estado tiene. Con ratón basta pasar por encima.
- El juego tiene música y efectos de sonido, con un control de volumen para cada cosa en la pantalla de inicio y en la pausa.
- Mientras se prueban las mecánicas, todos los personajes están disponibles desde el principio, en nivel 1.
- El progreso se guarda en el navegador.

## Desarrollo

Hace falta Node 22.18 o posterior.

| Orden | Qué hace |
| --- | --- |
| `npm install` | Instala las dependencias |
| `npm run dev` | Abre el juego en local con recarga automática |
| `npm test` | Prueba las reglas del combate, la campaña y el guardado |
| `npm run simular` | Imprime la tabla de equilibrio con miles de batallas automáticas |
| `npm run build` | Comprueba los tipos y genera el juego en `dist/` |

Las reglas están en `src/reglas/` y no dependen del motor. `src/batalla/` dibuja la batalla con Phaser 4, `src/main.ts` contiene los menús en HTML `src/arte/` los medallones en SVG y `src/sonido.ts` la música y los efectos, con la música sintetizada con Web Audio y las armas y voces grabadas, de Freesound con licencia CC0 o Atribución (créditos en `public/sonidos/CREDITOS.md`). Los efectos salen de los eventos del combate, así que una habilidad nueva suena sin trabajo extra. El arma con la que suena cada personaje y su voz están en `ARMA_DE` y `VOZ_AGUDA`, en ese mismo archivo.

`pruebas/` guarda recorridos de juego para el ejecutor de la skill `web-game-playtest`, que se lanzan contra `npm run preview`.

Cada cambio en `main` se publica solo en GitHub Pages.
