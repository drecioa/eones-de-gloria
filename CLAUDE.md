# Eones de Gloria

Videojuego de navegador inspirado en Galaxy of Heroes, con personajes históricos y mitológicos.

## Herramientas (usar siempre)

- **ponytail**: se activa sola en cada sesión. La solución más simple que funcione. Antes de entregar código, pasa `/ponytail-review`.
- **rtk**: comprime la salida de los comandos de Bash mediante un hook. Si un resultado sale vacío o ilegible, repítelo con `rtk bypass <comando>`.
- **headroom**: servidor MCP. Usa `headroom_compress` con textos largos (logs, JSON, datos) y `headroom_retrieve` para recuperar el original.
- **Skills de juegos** en `.claude/skills/`: carga la que corresponda antes de tocar combate y progresión (`rpg`, `game-ai`), interfaz (`game-ui-ux`), gráficos y sensaciones (`game-visuals`, `game-feel`, `create-game-assets`), sonido (`audio-design`), guardado (`save-systems`) o rendimiento (`performance-optimization`).
- Las tres primeras las instala `.claude/instalar.sh` desde el entorno de nube «eones-de-gloria». Si falta alguna en una sesión, avisa en vez de seguir sin ella.
- Prueba los cambios del juego en un navegador real con `web-game-playtest`.

El motor aún no está elegido: hay skills para Phaser (`phaser-core`) y PixiJS (`pixijs-rendering`).

Las skills de juegos vienen de `gamedev-skills/awesome-gamedev-agent-skills` (commit `2edd54a`, Apache-2.0).
