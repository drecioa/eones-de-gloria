// Datos de cada personaje en el campo y los sitios que ocupa cada bando.
import type { Ficha } from './luchador.ts';

/** `alcance`: a cuántos metros se planta para golpear; sin él ataca desde su sitio. `alto`: a qué altura va su barra. */
export const FICHAS: Record<string, Omit<Ficha, 'puesto'>> = {
  zeus: { alto: 2.45 }, cesar: { alcance: 1.45 }, arturo: { alcance: 1.6, alto: 2.35 }, valquiria: { alcance: 1.75, alto: 2.5 }, aquiles: { alcance: 1.75 }, juana: { alcance: 1.4 }, thor: { alcance: 1.3 }, merlin: { alto: 2.5 },
  wukong: { alcance: 1.6, alto: 2.45 }, barbanegra: { alcance: 1.45, alto: 2.4 }, medusa: { alto: 2.5 }, gengis: {}, anubis: { alcance: 1.8, alto: 2.5, paso: 3.7 }, samurai: { alcance: 1.5, alto: 2.35 }, jaguar: { alcance: 1.45, alto: 2.45 }, cleopatra: { alcance: 1.25 },
  atenea: { alcance: 1.75, alto: 2.45 }, hercules: { alcance: 1.6, alto: 2.6, impacto: 1, piel: true }, leonidas: { alcance: 1.9, alto: 2.45 }, hefesto: { alcance: 1.35 }, isis: { alto: 2.45 }, ramses: { alto: 2.4, impacto: 1.22 }, momia: { alcance: 1.05, paso: 3 },
  adriano: { alcance: 1.45 }, legionario: { alcance: 1.45, alto: 2.35 }, cid: { alcance: 1.55, alto: 2.3 }, templario: { alcance: 1.6 }, jinete: { alto: 2.35 }, odin: { alcance: 1.75, alto: 2.35 }, loki: { alcance: 1.25, alto: 2.55 }, ragnar: { alcance: 1.45 }, escudera: { alcance: 1.35 },
  amaterasu: { alto: 2.45 }, tomoe: { alcance: 1.75 }, musashi: { alcance: 1.45 }, ninja: {}, viriato: { alcance: 1.45, alto: 2.3 }, isabel: { alto: 2.45 }, capitan: { alcance: 2.1, alto: 2.4 }, quijote: { alcance: 2.5, alto: 2.3 }, lezo: { alto: 2.45, impacto: 1 }, tercio: { alcance: 3.4, alto: 2.45, paso: 2 },
  moctezuma: { alto: 2.6 }, cuauhtemoc: { alcance: 1.45, alto: 2.3 }, quetzalcoatl: { alto: 2.6 }, inmortal: { alcance: 1.7 }, guanyu: { alcance: 1.85, alto: 2.35 }, mulan: { alcance: 1.45 }, terracota: { alcance: 1.7 }, gilgamesh: { alcance: 1.45, alto: 2.45 },
  boudica: { alcance: 1.7 }, morrigan: { alto: 2.35 }, druida: { alcance: 1.2, alto: 2.55, falda: 0.14 }, bonny: { alcance: 1.45 },
  mirmidon: { alcance: 1.75, alto: 2.35 }, arquero: { alto: 2.35, impacto: 1.22 }, trajano: { alcance: 1.4 }, dama: { alto: 2.4 }, pelayo: { alcance: 1.55 }, almogavar: { alcance: 1.75, alto: 2.3 }, agustina: { alcance: 1.55 }, batu: { alcance: 1.55 },
  subotai: {}, khutulun: { alcance: 1.05 }, chamana: {}, huitzilopochtli: { alto: 2.55 }, tezcatlipoca: { alto: 2.55 }, ciro: { alcance: 1.75 }, jerjes: { alto: 2.5 }, artemisia: { alcance: 1.5 },
  rostam: { alcance: 1.5, alto: 2.45 }, anahita: {}, suntzu: { alcance: 1.55 }, nuwa: {}, enkidu: { alcance: 1.5, alto: 2.55 }, hammurabi: {}, enheduanna: {}, ishtar: { alto: 2.45, impacto: 1.24 },
  marduk: { alcance: 1.5, alto: 2.55 }, vercingetorix: { alcance: 1.65, alto: 2.45 }, cuchulainn: { alcance: 1.8, alto: 2.35 }, chingshih: { alcance: 1.55 }, drake: {}, grace: { alcance: 1.55 }, matasanos: { alcance: 1.4 }, balduino: { alcance: 1.55, alto: 2.4, impacto: 0.54 },
  godofredo: { alcance: 1.65, alto: 2.4 }, molay: { alcance: 1.65 }, ricardo: { alcance: 1.4, alto: 2.3 }, hospitalario: { alcance: 1.4 }, guillermo: { alcance: 1.55, alto: 2.65 }, bismarck: { alcance: 1.55, alto: 2.4 }, federico: { alcance: 1.5, alto: 2.35, impacto: 0.76 }, baronrojo: { alto: 2.25 },
  hildegarda: {}, teutonico: { alcance: 1.75, alto: 2.55 }, constantino: { alcance: 1.75 }, belisario: { alcance: 1.55, alto: 2.3 }, justiniano: {}, teodora: {}, varego: { alcance: 1.5, alto: 2.45 }, ana: {},
  ivan: { alto: 2.4 }, nevski: { alcance: 1.65, alto: 2.35 }, pedro: { alcance: 1.55, alto: 2.6 }, catalina: {}, rasputin: { alto: 2.3 }, ilia: { alcance: 1.5, alto: 2.5 }, lincoln: { alcance: 1.4, alto: 2.7 }, grant: { alcance: 1.55 },
  sherman: {}, tubman: {}, brigada: { alcance: 1.8, alto: 2.35 }, eisenhower: { alto: 2.35, impacto: 1.12 }, patton: { alto: 2.3, impacto: 1.3 }, macarthur: { alto: 2.35, impacto: 1.12 }, marine: { alto: 2.3 }, rosie: { alto: 2.2, impacto: 0.95 },
  napoleon: { alcance: 1.55 }, luis: { alcance: 1.5 }, carlomagno: { alcance: 1.65, alto: 2.5 }, richelieu: {}, dartagnan: { alcance: 1.65 }, tudor: {}, enrique: { alcance: 1.65, alto: 2.25 }, nelson: { alcance: 1.55 },
  wellington: { alcance: 1.55, alto: 2.35 }, nightingale: {}, soliman: { alto: 2.5 }, mehmed: { alcance: 1.55, alto: 2.4 }, jenizaro: { alcance: 1.5, alto: 2.35 }, barbarroja: { alcance: 1.55, alto: 2.35 }, derviche: { alto: 2.25 }, abderraman: {},
  almanzor: { alcance: 1.55, alto: 2.3 }, tariq: { alcance: 1.75, alto: 2.35 }, wallada: {}, averroes: {},
};
/** Sitios de cada bando: el centro de la primera fila, que es del líder, sus dos lados y la segunda fila. Los ocupan primero los que pelean cuerpo a cuerpo. */
export const PUESTOS: [number, number][][] = [
  [[-2.4, 0.1], [-1.5, 2.1], [-3.2, -1.6], [-3.8, 1.9], [-4.7, 0.5]],
  [[2.2, -0.4], [1.9, -3.1], [3.9, 1.1], [3.7, -2.1], [5.8, -1.5]],
];
/** Sitios de cada flota, en el orden de las reglas: el buque insignia detrás, tres en línea y la reserva, a lo lejos. */
export const FONDEOS: [number, number][][] = [
  [[-10.4, -3], [-4.7, 4.2], [-2.3, -1], [-5.6, -8], [-12.4, -19], [-3.8, -21]],
  [[10.2, -3.4], [4.7, 3.9], [2.6, -1.5], [6, -8.4], [12.4, -20], [4.2, -22]],
];
