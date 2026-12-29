# Eones de Gloria

Videojuego de navegador inspirado en Galaxy of Heroes, con personajes históricos y mitológicos.

## Herramientas (usar siempre)

- **ponytail**: se activa sola en cada sesión. La solución más simple que funcione. Antes de entregar código, usa la skill `revisar-ponytail`. Es la misma revisión que `/ponytail-review`, que la nube bloquea, igual que `ponytail-audit` (usa `auditar-ponytail`) y `ponytail-debt` (usa `deuda-ponytail`). Si la skill no se carga, lee su `SKILL.md` en `.claude/skills/` y síguelo.
- **rtk**: resume la salida de los comandos. Escribe `rtk` delante de los que den mucha salida: `rtk git status`, `rtk npm test`, `rtk tsc`. No es automático, porque la nube no permite que un hook reescriba comandos. Si un resultado sale vacío o ilegible, repítelo con `rtk bypass <comando>`. Ignora su aviso «No hook installed»: ejecutar `rtk init -g` volvería a bloquear los comandos.
- **headroom**: antes de leer un texto largo (logs, JSON, datos), pásalo por `comprimir <archivo>` o `… | comprimir`. Para lo que el resumen omita, busca en el original. No uses el resumen para editar código.
- **Skills de juegos** en `.claude/skills/`: carga la que corresponda antes de tocar combate y progresión (`rpg`, `game-ai`, `ai-behavior-trees-utility-ai`), interfaz (`game-ui-ux`), gráficos y sensaciones (`game-visuals`, `game-feel`, `create-game-assets`, `shader-programming`), sonido (`audio-design`), guardado (`save-systems`) o rendimiento (`performance-optimization`).
- Las tres primeras las instala `.claude/instalar.sh` desde el entorno de nube «eones-de-gloria». Si falta alguna en una sesión, avisa en vez de seguir sin ella.
- Prueba los cambios del juego en un navegador real con `web-game-playtest`.

Las batallas son en 3D con three.js (`threejs-scene-setup`, `threejs-materials-lighting`, `threejs-gltf-loading`), en `src/batalla/`, y los menús, HTML. La cámara de la batalla no se mueve nunca. Los modelos están en `public/modelos/` y se rehacen con `scripts/modelos/construir.sh`. Los prototipos van en `prototypes/`, sin que el juego importe nada de ellos (`prototype-fast`). Las reglas del juego van en `src/reglas/`, sin importar three.js, y se prueban con `npm test`. Tras tocar números de combate, ejecuta `npm run simular` y revisa la tabla.

Los sonidos son grabaciones de Freesound (CC0 o CC BY). Qué suena con cada arma, habilidad, efecto y campo está en `src/partitura.ts`; las grabaciones, en el catálogo de `scripts/sonidos.py`, que rehace `public/sonidos/`, sus créditos y `src/tomas.json`. Un personaje o una habilidad nuevos llevan su línea en la partitura.

Antes de entregar: `npm test`, `npm run build` y los recorridos de `pruebas/` contra `npm run preview`.

Las skills de juegos vienen de `gamedev-skills/awesome-gamedev-agent-skills` (commit `2edd54a`, Apache-2.0).

Las skills `revisar-ponytail`, `auditar-ponytail` y `deuda-ponytail` son copias de `DietrichGebert/ponytail` v5.4.0 (MIT) con otro nombre. Si actualizas el plugin en `.claude/instalar.sh`, actualízalas también.
