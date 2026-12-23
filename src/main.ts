// Arranque del juego y pantallas de menú en HTML. La batalla la dibuja Phaser (batalla/EscenaBatalla.ts).
import Phaser from 'phaser';
import { EscenaBatalla, type DatosBatalla } from './batalla/EscenaBatalla.ts';
import { medallonUrl } from './arte/medallon.ts';
import { HEROES, NIVEL_MAX, factorAtaque, factorNivel, parteProteccion, type Heroe } from './reglas/heroes.ts';
import { CAMPANA, TAM_EQUIPO, enemigosDe, equipoDe, ganar, leerProgreso, progresoNuevo } from './reglas/campana.ts';

const CLAVE = 'eones-de-gloria';
const pantalla = document.querySelector<HTMLElement>('#pantalla')!;

// El guardado puede fallar (modo privado, almacenamiento lleno o desactivado): el juego sigue sin guardar.
let seGuarda = true;
let progreso = progresoNuevo();
try {
  progreso = leerProgreso(localStorage.getItem(CLAVE)) ?? progreso;
} catch {
  seGuarda = false;
}
function guardar() {
  try {
    localStorage.setItem(CLAVE, JSON.stringify(progreso));
  } catch {
    seGuarda = false;
  }
}

const juego = new Phaser.Game({
  type: Phaser.AUTO,
  parent: 'lienzo',
  width: 1280,
  height: 720,
  backgroundColor: '#101426',
  scale: { mode: Phaser.Scale.FIT },
  scene: [],
});
juego.scene.add('batalla', EscenaBatalla, false);

const medallon = (h: Heroe, alt = '') => `<img class="medallon" src="${medallonUrl(h)}" alt="${alt}" width="256" height="256">`;
const nombres = (ids: string[]) => ids.map((id) => HEROES[id].nombre).join(', ');

/** Cambia de pantalla. Todo el HTML sale de datos del propio juego, nunca de texto del jugador. */
function pintar(clase: string, html: string, acciones: Record<string, (boton: HTMLElement) => void>) {
  pantalla.className = clase;
  pantalla.innerHTML = html;
  pantalla.onclick = (e) => {
    const boton = (e.target as HTMLElement).closest<HTMLElement>('button[data-a]');
    if (boton) acciones[boton.dataset.a!]?.(boton);
  };
  pantalla.querySelector<HTMLElement>('[data-foco]')?.focus();
}

function inicio() {
  let confirmado = false;
  pintar('centro', `
    <h1>Eones de Gloria</h1>
    <p>Batallas por turnos entre héroes de la historia y de los mitos.</p>
    <div class="fila">${['atenea', 'aquiles', 'cesar', 'cleopatra'].map((id) => medallon(HEROES[id])).join('')}</div>
    <button class="principal" data-a="jugar" data-foco>${progreso.ganadas ? 'Continuar' : 'Jugar'}</button>
    ${progreso.ganadas ? '<button data-a="borrar">Borrar el progreso</button>' : ''}
    <small>${seGuarda ? 'Versión piloto. El progreso se guarda en este navegador.' : 'Este navegador no permite guardar el progreso.'}</small>`, {
    jugar: campana,
    borrar: (boton) => {
      if (!confirmado) {
        confirmado = true;
        boton.textContent = 'Pulsa otra vez para borrarlo todo';
        return;
      }
      progreso = progresoNuevo();
      guardar();
      inicio();
    },
  });
}

function campana() {
  pintar('', `
    <h1>Campaña</h1>
    <ol class="batallas">${CAMPANA.map((b, i) => {
      const ganada = i < progreso.ganadas, abierta = i <= progreso.ganadas;
      return `<li><button data-a="b${i}" class="${ganada ? 'ganada' : ''}" ${abierta ? '' : 'disabled'} ${i === Math.min(progreso.ganadas, CAMPANA.length - 1) ? 'data-foco' : ''}>
        <small>Batalla ${i + 1} · ${ganada ? 'Ganada' : abierta ? 'Disponible' : 'Bloqueada'}</small>
        <b>${b.nombre}</b>
        <span class="fila">${b.enemigos.map((id) => medallon(HEROES[id])).join('')}</span>
        <small>Enemigos de nivel ${b.nivel}: ${nombres(b.enemigos)}.${b.premio && !ganada ? ` Premio: ${HEROES[b.premio].nombre}.` : ''}</small>
      </button></li>`;
    }).join('')}</ol>
    <div class="fila fin"><button data-a="inicio">Inicio</button></div>`,
    { inicio, ...Object.fromEntries(CAMPANA.map((_, i) => [`b${i}`, () => equipo(i)])) });
}

function equipo(i: number, elegidos = [...progreso.equipo], visto = elegidos[0]) {
  const b = CAMPANA[i];
  const h = HEROES[visto], nivel = progreso.niveles[visto], f = factorNivel(nivel);
  const dentro = elegidos.includes(visto), lleno = elegidos.length === TAM_EQUIPO;
  pintar('', `
    <h1>Batalla ${i + 1}: ${b.nombre}</h1>
    <div class="fila rivales"><span>Enemigos de nivel ${b.nivel}:</span>${b.enemigos.map((id) => medallon(HEROES[id], HEROES[id].nombre)).join('')}</div>
    <div class="equipo-cuerpo">
      <ul class="plantel">${Object.keys(progreso.niveles).map((id) => {
        const puesto = elegidos.indexOf(id);
        return `<li><button class="heroe" data-a="ver" data-id="${id}" aria-pressed="${puesto >= 0}" ${id === visto ? 'data-foco' : ''}>
          ${medallon(HEROES[id])}<span>${HEROES[id].nombre}</span><small>Nivel ${progreso.niveles[id]} · ${HEROES[id].papel}</small>
          ${puesto >= 0 ? `<span class="puesto">${puesto === 0 ? 'Líder' : puesto + 1}</span>` : ''}
        </button></li>`;
      }).join('')}</ul>
      <aside class="ficha" aria-live="polite">
        <h2>${h.nombre}</h2>
        <small>${h.bando} · ${h.papel} · Nivel ${nivel}${nivel === NIVEL_MAX ? ' (máximo)' : ''}</small>
        <dl><div><dt>Vida</dt><dd>${Math.round(h.vida * f)}</dd></div><div><dt>Protección</dt><dd>${Math.round(Math.round(h.vida * f) * parteProteccion(nivel))}</dd></div><div><dt>Ataque</dt><dd>${Math.round(h.ataque * factorAtaque(nivel))}</dd></div>
          <div><dt>Defensa</dt><dd>${h.defensa}</dd></div><div><dt>Velocidad</dt><dd>${h.velocidad}</dd></div></dl>
        <p><b>${h.especial.nombre}</b> (recarga ${h.especial.recarga}): ${h.especial.texto}</p>
        <p><b>${h.talento.nombre}</b>: ${h.talento.texto}</p>
        <div class="fila">
          <button data-a="cambiar" ${!dentro && lleno ? 'disabled' : ''}>${dentro ? 'Quitar del equipo' : 'Añadir al equipo'}</button>
          ${dentro && elegidos[0] !== visto ? '<button data-a="lider">Hacer líder</button>' : ''}
        </div>
        ${!dentro && lleno ? '<small>El equipo está completo: quita a alguien antes.</small>' : ''}
      </aside>
    </div>
    <div class="fila fin">
      <button data-a="volver">Volver</button>
      <span>${elegidos.length} de ${TAM_EQUIPO} elegidos. Líder: ${elegidos.length ? HEROES[elegidos[0]].nombre : 'ninguno'}.</span>
      <button class="principal" data-a="luchar" ${lleno ? '' : 'disabled'}>Luchar</button>
    </div>`, {
    volver: campana,
    ver: (boton) => equipo(i, elegidos, boton.dataset.id!),
    cambiar: () => equipo(i, dentro ? elegidos.filter((id) => id !== visto) : [...elegidos, visto], visto),
    lider: () => equipo(i, [visto, ...elegidos.filter((id) => id !== visto)], visto),
    luchar: () => {
      progreso.equipo = elegidos;
      guardar();
      luchar(i);
    },
  });
}

function luchar(i: number) {
  const b = CAMPANA[i];
  pantalla.className = 'hud';
  pantalla.onclick = null;
  pantalla.replaceChildren();
  const datos: DatosBatalla = {
    nombre: `Batalla ${i + 1}: ${b.nombre}`,
    aliados: equipoDe(progreso),
    enemigos: enemigosDe(b),
    escenario: b.escenario,
    hud: pantalla,
    alTerminar: (victoria) => resultado(i, victoria),
  };
  juego.scene.start('batalla', datos);
}

function resultado(i: number, victoria: boolean) {
  const cambios = victoria ? ganar(progreso, i) : null;
  if (cambios) guardar();
  const ultima = i === CAMPANA.length - 1;
  pintar('centro', `
    <h1>${victoria ? 'Victoria' : 'Derrota'}</h1>
    ${cambios?.premio ? `${medallon(HEROES[cambios.premio])}<p><b>${HEROES[cambios.premio].nombre}</b> se une a tu equipo.</p>` : ''}
    ${cambios?.suben.length ? `<p>Suben de nivel: ${nombres(cambios.suben)}.</p>` : ''}
    ${victoria && ultima ? '<p>Has completado la campaña de la versión piloto. ¡Gracias por jugar!</p>' : ''}
    ${victoria ? '' : '<p>Prueba otro equipo u otro líder, o repite una batalla anterior para subir de nivel.</p>'}
    <div class="fila">
      ${victoria && !ultima ? '<button class="principal" data-a="siguiente" data-foco>Siguiente batalla</button>' : ''}
      <button data-a="repetir" ${victoria ? '' : 'class="principal" data-foco'}>${victoria ? 'Repetir' : 'Reintentar'}</button>
      <button data-a="campana" ${victoria && ultima ? 'data-foco' : ''}>Campaña</button>
    </div>`, {
    siguiente: () => equipo(i + 1),
    repetir: () => equipo(i),
    campana,
  });
}

inicio();
