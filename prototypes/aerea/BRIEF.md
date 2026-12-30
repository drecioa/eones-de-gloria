# Prototipo: batalla aérea por alturas

- **Pregunta:** ¿es divertido pelear por la altura, es decir, elegir entre atacar, picar y remontar?
- **Acción central:** ganar altura para gastarla en un picado.
- **De usar y tirar:** sí. El juego no importa nada de aquí; si se aprueba, se reescribe en `src/`.
- **Se queda si:** Diego remonta y pica a propósito sin que nadie se lo diga, y repite la batalla.
- **Se descarta si:** remontar se siente como perder un turno, o si siempre conviene la misma acción.
- **Fuera de la prueba:** el sonido, los modelos y la progresión.

Jugar: `npm run dev` y abrir `/prototypes/aerea/`. Simular: `node prototypes/aerea/simular.js`.
Los números que se ajustan están en `K`, al principio de `reglas.js`.

**Resultado (2026-12-30): se queda.** A Diego le encanta la mecánica. En simulación, usar bien la altura gana en torno al 60 %; ignorarla o remontar siempre, casi nunca. Lecciones: el escenario se queda quieto; los bandos se enfrentan en la misma diagonal que en tierra y mar; y como con profundidad la altura no se ve en la pantalla, la dicen tres casillas junto a la etiqueta, que también avisan de las bombas. Las líneas verticales, las bases de color y la losa roja no se entendían.

## Segunda pregunta: el zepelín

- **Pregunta:** ¿es divertido derribar a un coloso por partes?
- **Cómo va:** cada motor roto lo baja una altura; la góndola de bombas marca una altura y la bombardea en su turno siguiente; el globo está protegido hasta romper las dos góndolas.
- **Se queda si:** Diego cambia de objetivo según el momento y sale de la altura marcada sin que nadie se lo diga.
- **Se descarta si:** se siente como pegar a un saco con mucha vida.

**Resultado (provisional, 2026-12-30):** en simulación, jugar bien gana en torno al 90 %, se empiece por los motores o por las góndolas; no esquivar las bombas o ignorar la altura, casi nunca. Falta que Diego lo juegue.
