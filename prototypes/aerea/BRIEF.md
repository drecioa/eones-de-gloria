# Prototipo: batalla aérea por alturas

- **Pregunta:** ¿es divertido pelear por la altura, es decir, elegir entre atacar, picar y remontar?
- **Acción central:** ganar altura para gastarla en un picado.
- **De usar y tirar:** sí. El juego no importa nada de aquí; si se aprueba, se reescribe en `src/`.
- **Se queda si:** Diego remonta y pica a propósito sin que nadie se lo diga, y repite la batalla.
- **Se descarta si:** remontar se siente como perder un turno, o si siempre conviene la misma acción.
- **Fuera de la prueba:** los colosos (serán otro prototipo), el sonido, los modelos y la progresión.

Jugar: `npm run dev` y abrir `/prototypes/aerea/`. Simular: `node prototypes/aerea/simular.js`.
Los números que se ajustan están en `K`, al principio de `reglas.js`.

**Resultado (2026-12-30): se queda.** A Diego le encanta la mecánica. En simulación, usar bien la altura gana en torno al 60 %; ignorarla o remontar siempre, casi nunca. Lección: el escenario se queda quieto, y los bandos se colocan en cuña, encarados y a distintas alturas; en fila y con el suelo en marcha parecía una carrera.
