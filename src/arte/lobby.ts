// Salas del lobby. Cada temática es solo un fondo pintado (public/lobby/<id>.webp): los accesos son los mismos en todas.
// Las pinturas comparten composición: la mesa con el mapa de la campaña abajo y el armero de la colección a la izquierda.
export const TEMAS = [
  { id: 'taberna', nombre: 'Taberna española del siglo XVI' },
  { id: 'romano', nombre: 'Acuartelamiento romano' },
  { id: 'mongol', nombre: 'Campamento mongol' },
];

export const fondoUrl = (t: (typeof TEMAS)[number]) => `lobby/${t.id}.webp`;
