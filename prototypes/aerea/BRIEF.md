# Prototipo: batalla aérea por alturas

- **Pregunta:** ¿es divertido pelear por la altura, es decir, elegir entre atacar, picar y remontar?
- **Acción central:** ganar altura para gastarla en un picado.
- **De usar y tirar:** sí. El juego no importa nada de aquí; si se aprueba, se reescribe en `src/`.
- **Se queda si:** Diego remonta y pica a propósito sin que nadie se lo diga, y repite la batalla.
- **Se descarta si:** remontar se siente como perder un turno, o si siempre conviene la misma acción.
- **Fuera de la prueba:** los colosos (serán otro prototipo), el sonido, los modelos y la progresión.

Jugar: `npm run dev` y abrir `/prototypes/aerea/`. Simular: `node prototypes/aerea/simular.js`.
Los números que se ajustan están en `K`, al principio de `reglas.js`.

**Resultado (provisional, 2026-12-30):** funciona de principio a fin. En simulación, usar bien la altura gana en torno al 70 %; ignorarla o remontar siempre, el 0 %. Falta que Diego lo juegue para saber si divierte.
