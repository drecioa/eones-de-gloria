// Arranque del juego y pantallas de menú en HTML. La batalla en 3D está en batalla/batalla.ts y se descarga al jugar la primera.
import { TEXTO_MARCA, iconoBasico, iconoExperiencia, iconoGema, iconoHabilidad, iconoLider, iconoOro, iconoPapel, iconoPasiva, iconoPieza, type MarcaLider } from './arte/iconos.ts';
import { TEMAS, fondoUrl } from './arte/lobby.ts';
import { GRADOS, aroUrl, medallonUrl, retratoUrl } from './arte/medallon.ts';
import { HABILIDAD_MAX, mejoraDe, recargaReal, textoDe, tipoMejora, type Habilidad } from './reglas/habilidades.ts';
import { HEROES, NIVEL_MAX, afinidad, type Etiqueta, type Heroe } from './reglas/heroes.ts';
import { AERONAVES, ALTURAS, NAVES, SALIDA, ZEPELIN } from './reglas/aeronaves.ts';
import { BARCOS, EN_LINEA, type Barco } from './reglas/barcos.ts';
import { CRITERIOS, ESTRELLAS_MAX, FRAGMENTOS, FRAGMENTOS_POR_VICTORIA, GRADO_MAX, PIEZAS, costeNivel, costePieza, estadisticas as calcular, experienciaPara, indicePieza, mejorasEnemigo, miembro, miembroBarco, ordenar, poder, ponerPieza, recompensa, costeHabilidad, delCapitan, habilidadesDe, nivelParaHabilidad, subirHabilidad, topeHabilidad, subirEstrella, subirEstrellaBarco, subirNivel, subirNivelBarco } from './reglas/progresion.ts';
import { alLograr, controlesSonido, fanfarria, musica, sonarCartas, suena } from './sonido.ts';
import { CAMPANA, CAMPANAS, COSTE_BATALLA, ENERGIA_MAX, EQUIPOS_MAX, ESTRELLAS_BATALLA, TAM_EQUIPO, colocar, energia, enemigosDe, esperaEnergia, flotaDe, nivelPedido, puedeLuchar, equipoDe, escuadrillaDe, estrellasDe, estrellasPorBajas, ganar, leerProgreso, progresoNuevo, simular, type Frente } from './reglas/campana.ts';
import { RAREZAS, SOBRES, SOBRE_GRATIS, abrirSobre, hayGratis, puedeAbrir, type Carta, type Sobre } from './reglas/tienda.ts';

const CLAVE = 'eones-de-gloria', CLAVE_TEMA = 'eones-de-gloria-tema', PENDIENTE = 'eones-de-gloria-pendiente';
const pantalla = document.querySelector<HTMLElement>('#pantalla')!;

// El guardado puede fallar (modo privado, almacenamiento lleno o desactivado): el juego sigue sin guardar.
let seGuarda = true;
let progreso = progresoNuevo();
/** La sala del lobby. Es una preferencia, como el volumen: no se borra con el progreso. */
let tema = TEMAS[0];
try {
  progreso = leerProgreso(localStorage.getItem(CLAVE)) ?? progreso;
  tema = TEMAS.find((t) => t.id === localStorage.getItem(CLAVE_TEMA)) ?? tema;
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

/** Medallón con el aro de su grado y la chapita de su papel. Sin grado, el que tiene el héroe del jugador. */
const medallon = (h: Heroe, alt = '', grado = miembro(progreso, h.id).grado!) => `<span class="medallon"><img src="${medallonUrl(h)}" alt="${alt}" width="256" height="256">` +
  `<img class="aro" src="${aroUrl(grado)}" alt=""><img class="papel" src="${iconoPapel(h.papel)}" alt="" title="${h.papel}"></span>`;
/** Un héroe, un barco o una aeronave, por su id. */
const unidad = (id: string): Heroe => HEROES[id] ?? NAVES[id] ?? ZEPELIN[id];
const nombres = (ids: string[]) => ids.map((id) => unidad(id).nombre).join(', ');
const misHeroes = () => Object.keys(progreso.niveles).map((id) => HEROES[id]);
const pasa = (h: Heroe, filtro: string) => !filtro || h.bando === filtro || h.papel === filtro || h.etiquetas.includes(filtro as Etiqueta);
/** Desplegable para filtrar una lista de héroes o de barcos por bando, papel o etiqueta. */
function selectFiltro(heroes: Heroe[], filtro: string) {
  const opciones = (nombre: string, valores: string[]) => `<optgroup label="${nombre}">${[...new Set(valores)]
    .map((v) => `<option ${v === filtro ? 'selected' : ''}>${v}</option>`).join('')}</optgroup>`;
  return `<select aria-label="Filtrar"><option value="">Todos</option>${opciones('Bando', heroes.map((h) => h.bando))}${opciones('Papel', heroes.map((h) => h.papel))}${opciones('Etiqueta', heroes.flatMap((h) => h.etiquetas))}</select>`;
}
/** Estadísticas del héroe en el nivel que tiene el jugador, como lista de definiciones. */
function estadisticas(h: Heroe, m = miembro(progreso, h.id)) {
  const e = calcular(h, m);
  const datos = { Vida: e.vida, Protección: e.proteccion, Ataque: Math.round(e.ataque), Defensa: e.defensa, Velocidad: e.velocidad };
  // A un buque insignia nadie le ataca: su vida y su defensa no dicen nada.
  const cuales = BARCOS[h.id]?.insignia ? ['Ataque', 'Velocidad'] : Object.keys(datos);
  return `<dl>${Object.entries(datos).filter(([k]) => cuales.includes(k)).map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl>`;
}
const ROMANOS = GRADOS.map((g) => g[0]);
const lista = new Intl.ListFormat('es');
const estrellas = (n: number, max = ESTRELLAS_MAX) => `<span class="estrellas" role="img" aria-label="${n} de ${max} estrellas">${'★'.repeat(n)}<i>${'★'.repeat(max - n)}</i></span>`;
/** Cómo se llama una victoria según sus estrellas de batalla. */
const VICTORIAS = ['', 'Pírrica', 'Ajustada', 'Heroica'];
/** Los fragmentos y los planos de una victoria, en una frase. */
const fragmentosGanados = (r: { fragmentos: string[]; planos: string[] }) => [['fragmentos', r.fragmentos], ['planos', r.planos]].filter(([, ids]) => ids.length)
  .map(([que, ids]) => `${FRAGMENTOS_POR_VICTORIA} ${que} de ${lista.format((ids as string[]).map((id) => unidad(id).nombre))}`).join(' y ');
const misMejoras = (id: string) => `${estrellas(miembro(progreso, id).estrellas!)} Grado ${ROMANOS[miembro(progreso, id).grado! - 1]}`;
/** Nivel, estrellas y grado de los enemigos de una batalla, en una línea corta. */
const fuerzaEnemiga = (nivel: number) => `nivel ${nivel} · ${mejorasEnemigo(nivel).estrellas} ★ · grado ${ROMANOS[mejorasEnemigo(nivel).grado - 1]}`;
/** El jugador puede pagar ya una estrella o una pieza de este héroe. La colección lo marca; el oro no cuenta, porque vale para todos. */
function mejorable(id: string) {
  const m = miembro(progreso, id);
  return (m.estrellas! < ESTRELLAS_MAX && (progreso.fragmentos[id] ?? 0) >= FRAGMENTOS[m.estrellas! - 1])
    || PIEZAS.some((_, t) => !m.puestas!.includes(t) && progreso.piezas[indicePieza(m.grado!, t)] >= costePieza(m.grado!));
}
/** Dónde se consigue algo: las batallas que cumplen la condición, contadas desde 1. */
function dondeSeGana(da: (i: number) => boolean) {
  const cuales = CAMPANA.flatMap((_, i) => (da(i) ? [String(i + 1)] : []));
  return cuales.length ? `${cuales.length > 1 ? 'Lo dan las batallas' : 'Lo da la batalla'} ${lista.format(cuales)}.` : 'Todavía no lo da ninguna batalla.';
}
/** Cómo se llama cada puesto de la escuadrilla: por la altura a la que sale. */
const puestoAereo = (n: number) => `${n + 1} · ${ALTURAS[SALIDA[n]]}`;
/** Cómo se llama cada puesto de la escuadra, en su orden. */
const nombrePuesto = (n: number) => (n === 0 ? 'Insignia' : n <= EN_LINEA ? `Línea ${n}` : `Reserva ${n - EN_LINEA}`);
/** Los barcos y las aeronaves del jugador: los de los capitanes que tiene. */
const mias = (naves: Record<string, Barco>) => Object.values(naves).filter((x) => x.capitan in progreso.niveles), misBarcos = () => mias(BARCOS), misAeronaves = () => mias(AERONAVES);
const planosPara = (id: string) => { const m = miembroBarco(progreso, id); return m.estrellas! < ESTRELLAS_MAX && (progreso.planos[id] ?? 0) >= FRAGMENTOS[m.estrellas! - 1]; };
const botin = (r: ReturnType<typeof recompensa>) => `${r.oro} de oro, ${r.gemas} gemas, ${r.experiencia} de experiencia, ${r.cantidad} piezas de cada tipo de grado ${ROMANOS[r.grado - 1]} (${GRADOS[r.grado - 1][1]})`;
/** Lo que el jugador lleva encima: su nivel con la experiencia hacia el siguiente, oro, gemas y energía, con lo que falta para la siguiente unidad. */
function bolsa() {
  const ahora = Date.now(), espera = Math.ceil(esperaEnergia(progreso, ahora) / 60_000);
  const exp = progreso.jugador < NIVEL_MAX ? ` · ${progreso.experiencia}/${experienciaPara(progreso.jugador)}` : '';
  return `<b class="bolsa jugador" title="Nivel de jugador y experiencia. Es el tope de nivel de tus personajes">Nivel ${progreso.jugador}${exp}</b><b class="bolsa oro">${progreso.oro} de oro</b><b class="bolsa gemas">${progreso.gemas} gemas</b>` +
    (progreso.pruebas ? '<b class="bolsa energia" title="Modo de pruebas">Energía infinita</b>' : `<b class="bolsa energia" title="${espera ? `Una más en ${espera} min` : 'Llena'}">Energía ${energia(progreso, ahora)}/${ENERGIA_MAX}</b>`);
}
const SIN_ENERGIA = `Cada batalla cuesta ${COSTE_BATALLA} de energía. Vuelve sola con el tiempo.`;
const textoNivel = (h: Heroe) => `Nivel ${progreso.niveles[h.id]}${progreso.niveles[h.id] === NIVEL_MAX ? ' (máximo)' : ''}`;

/** Cambia de pantalla. Todo el HTML sale de datos del propio juego, nunca de texto del jugador. */
function pintar(clase: string, html: string, acciones: Record<string, (boton: HTMLElement) => void>) {
  musica('menu');
  pantalla.className = clase;
  pantalla.innerHTML = html;
  pantalla.onclick = (e) => {
    const boton = (e.target as HTMLElement).closest<HTMLElement>('button[data-a]');
    if (boton) acciones[boton.dataset.a!]?.(boton);
  };
  pantalla.querySelector<HTMLElement>('[data-foco]')?.focus();
}

const ICONO_AJUSTES = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor"><circle cx="12" cy="12" r="7.5" stroke-width="4" stroke-dasharray="3 2.89"/><circle cx="12" cy="12" r="5" stroke-width="3"/></svg>';

/** El lobby: una sala pintada con los accesos del juego encima. La sala se elige en los ajustes y solo cambia el fondo. */
function inicio() {
  let confirmado = false;
  const ganadas = progreso.estrellasBatalla.reduce((a, n) => a + n, 0);
  pintar(`lobby ${tema.id}`, `
    <img class="fondo" src="${fondoUrl(tema)}" alt="">
    <header>
      <button class="redondo" data-a="ajustes" aria-label="Ajustes">${ICONO_AJUSTES}</button>
      <div><h1>Eones de Gloria</h1><p>${tema.nombre}</p></div>
      <button class="sala" data-a="ajustes">Cambiar de sala</button>
      ${bolsa()}
    </header>
    <button class="lugar" data-a="jugar" data-foco><b>Campaña</b><small>★ ${ganadas}/${CAMPANA.length * ESTRELLAS_BATALLA}</small></button>
    <button class="lugar" data-a="coleccion"><b>Colección</b><small>${misHeroes().length} personajes</small></button>
    <button class="lugar" data-a="tienda"><b>Tienda</b><small>${hayGratis(progreso, Date.now()) ? 'Sobre gratis' : 'Sobres'}</small></button>
    <dialog aria-labelledby="titulo-ajustes">
      <h2 id="titulo-ajustes">Ajustes</h2>
      <div class="fila temas" role="group" aria-label="Sala">${TEMAS.map((t) => `<button data-a="tema" data-id="${t.id}" aria-pressed="${t === tema}"><img src="${fondoUrl(t)}" alt="">${t.nombre}</button>`).join('')}</div>
      ${controlesSonido()}
      <button data-a="pruebas">Modo de pruebas (energía infinita): ${progreso.pruebas ? 'activado' : 'desactivado'}</button>
      <div class="fila">${progreso.ganadas ? '<button data-a="borrar">Borrar el progreso</button>' : ''}<button class="principal" data-a="cerrar">Cerrar</button></div>
      <small><a href="sonidos/CREDITOS.md" target="_blank">Créditos de los sonidos</a></small>
      <small>${seGuarda ? 'Versión piloto. El progreso se guarda en este navegador.' : 'Este navegador no permite guardar el progreso.'}</small>
    </dialog>`, {
    jugar: () => campana(),
    coleccion: () => coleccion(inicio),
    tienda: () => tienda(inicio),
    ajustes: () => ajustes(`[data-id=${tema.id}]`),
    cerrar: () => pantalla.querySelector('dialog')!.close(),
    tema: (boton) => {
      tema = TEMAS.find((t) => t.id === boton.dataset.id)!;
      try {
        localStorage.setItem(CLAVE_TEMA, tema.id);
      } catch { /* sin guardado: la sala vale hasta cerrar la pestaña */ }
      ajustes(`[data-id=${tema.id}]`);
    },
    pruebas: () => {
      progreso.pruebas = !progreso.pruebas;
      guardar();
      ajustes('[data-a=pruebas]');
    },
    borrar: (boton) => {
      if (!confirmado) {
        confirmado = true;
        boton.textContent = 'Pulsa otra vez para borrarlo todo';
        return;
      }
      progreso = { ...progresoNuevo(), pruebas: progreso.pruebas };
      guardar();
      inicio();
    },
  });
}

/** Abre los ajustes sobre el lobby recién pintado, con el foco en `foco`. */
function ajustes(foco: string) {
  inicio();
  pantalla.querySelector('dialog')!.showModal();
  pantalla.querySelector<HTMLElement>(foco)?.focus();
}

/** La campaña que se está viendo. Dura la sesión. */
let frente: Frente = 'tierra';
/** Pantalla en la que se elige con quién pelear en cada campaña. */
const elegirTropa = (i: number, f: Frente) => (f === 'tierra' ? equipo(i) : escuadra(i, 0, undefined, f === 'aire'));

/** `aviso` cuenta lo que acaba de dar una simulación, y `foco` devuelve el foco a su botón. */
function campana(aviso = '', foco = '') {
  const conEnergia = puedeLuchar(progreso, Date.now());
  const batallas = CAMPANAS[frente], deEstrellas = estrellasDe(progreso, frente);
  const sinGanar = deEstrellas.indexOf(0), ganadas = frente === 'tierra' ? progreso.ganadas : sinGanar < 0 ? batallas.length : sinGanar;
  pintar('', `
    <header class="fila"><h1>Campaña</h1>
      <span class="fila" role="group" aria-label="Campaña">${['Tierra', 'Mar', 'Aire'].map((v) => `<button data-a="${v.toLowerCase()}" aria-pressed="${v.toLowerCase() === frente}">${v}</button>`).join('')}</span>
      ${bolsa()}</header>
    <p class="cobro" role="status">${aviso || (conEnergia ? '' : SIN_ENERGIA)}</p>
    <ol class="batallas">${batallas.map((b, i) => {
      const ganada = i < ganadas, pide = nivelPedido(b), abierta = i <= ganadas && progreso.jugador >= pide, n = deEstrellas[i], r = recompensa(b, i, batallas.length);
      return `<li><button data-a="b${i}" class="${ganada ? 'ganada' : ''}" ${abierta ? '' : 'disabled'} ${i === Math.min(ganadas, batallas.length - 1) ? 'data-foco' : ''}>
        <small>Batalla ${i + 1} · ${ganada ? `${estrellas(n, ESTRELLAS_BATALLA)} ${VICTORIAS[n]}` : abierta ? 'Disponible' : i <= ganadas ? `Pide nivel de jugador ${pide}` : 'Bloqueada'}</small>
        <b>${b.nombre}</b>
        <span class="fila">${b.enemigos.map((id) => medallon(unidad(id), '', mejorasEnemigo(b.nivel).grado)).join('')}</span>
        <small>${{ tierra: 'Enemigos', mar: 'Escuadra enemiga', aire: 'Escuadrilla enemiga' }[frente]} de ${fuerzaEnemiga(b.nivel)}: ${nombres(b.enemigos)}.</small>
        <small class="botin">Botín: ${botin(r)}${r.fragmentos.length ? ', y fragmentos de cada enemigo' : ''}${r.planos.length ? ` y planos de ${lista.format(r.planos.map((id) => NAVES[id].nombre))}` : ''}.</small>${b.premio && !(b.premio in progreso.niveles) ? `<small>Premio: ${HEROES[b.premio].nombre}.</small>` : ''}
      </button>${n === ESTRELLAS_BATALLA ? `<button class="simular" data-a="s${i}" aria-label="Simular la batalla ${i + 1}" ${conEnergia ? '' : 'disabled'}>Simular</button>` : ganada ? '<small>Gánala sin bajas para poder simularla.</small>' : ''}</li>`;
    }).join('')}</ol>
    <div class="fila fin"><button data-a="inicio">Inicio</button><button data-a="tienda">Tienda</button><button data-a="coleccion">Colección</button>${frente === 'mar' ? '<button data-a="escuadras">Tus escuadras</button>' : ''}</div>`,
    {
      inicio,
      coleccion: () => coleccion(campana),
      tienda: () => tienda(campana),
      escuadras: () => { vista.pestana = 'Escuadras'; coleccion(campana); },
      ...Object.fromEntries((['tierra', 'mar', 'aire'] as const).map((f) => [f, () => { frente = f; campana('', `[data-a=${f}]`); }])),
      ...Object.fromEntries(batallas.map((_, i) => [`b${i}`, () => elegirTropa(i, frente)])),
      ...Object.fromEntries(batallas.map((b, i) => [`s${i}`, () => {
        const r = simular(progreso, i, Date.now(), frente);
        if (!r) return;
        guardar();
        campana(`Simulación de «${b.nombre}»: ganas ${botin(r)}, y ${fragmentosGanados(r)}. Tienes ${progreso.oro} de oro.${r.subidas ? ` Subes al nivel de jugador ${progreso.jugador}.` : ''}`, conEnergiaTras(i));
      }])),
    });
  if (foco) pantalla.querySelector<HTMLElement>(foco)?.focus();
}

/** Tras simular, el foco vuelve al botón, salvo que la energía se haya acabado y esté desactivado. */
const conEnergiaTras = (i: number) => (puedeLuchar(progreso, Date.now()) ? `[data-a=s${i}]` : `[data-a=b${i}]`);

const ICONO_VOLVER = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 4L6 12L15 20Z" fill="currentColor"/></svg>';
const ICONO_FAVORITO = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.5L3.6 12.2A5 5 0 0 1 12 6.6A5 5 0 0 1 20.4 12.2Z" fill="currentColor"/></svg>';
const ICONO_INICIO = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3L2 12H5V21H10V15H14V21H19V12H22Z" fill="currentColor"/></svg>';

/** Los equipos o las escuadras que hay guardados, uno por fila. Tocar una fila lanza `accion`; solo la colección, que los edita, deja borrarlos. */
const filasEquipos = (guardados: string[][], accion: 'editar' | 'cargar', foco = '') => `<ul class="equipos">${guardados.map((e, n) => {
  const deBarcos = guardados === progreso.escuadras, nombre = `${deBarcos ? 'Escuadra' : 'Equipo'} ${n + 1}`, m = (id: string) => (deBarcos ? miembroBarco : miembro)(progreso, id);
  return `<li>
  <button class="fila-equipo" data-a="${accion}" data-e="${n}" ${String(n) === foco || (!foco && !n) ? 'data-foco' : ''} aria-label="${accion === 'editar' ? 'Editar' : 'Usar'} ${nombre}: ${nombres(e)}">
    <span><b>${nombre}</b><small>Poder ${e.reduce((s, id) => s + poder(unidad(id), m(id)), 0)}</small></span>
    ${e.map((id) => `<span class="plaza">${medallon(unidad(id), '', m(id).grado)}<span class="nivel">${m(id).nivel}</span></span>`).join('')}
  </button>
  ${accion === 'editar' ? `<button class="redondo" data-a="borrar" data-e="${n}" aria-label="Borrar ${nombre}">✕</button>` : ''}
</li>`;
}).join('')}</ul>`;

/** Nivel que tiene ahora una habilidad de un personaje o de un barco. */
const nivelHabilidad = (id: string, h: Habilidad) => progreso.habilidades[id]?.[habilidadesDe(unidad(id)).indexOf(h)] ?? 0;
/** Las especiales y las pasivas, con lo que hacen a su nivel, para las fichas de elegir equipo. */
const textosHabilidades = (h: Heroe) => [...h.especiales, ...h.talentos].map((e) => {
  const nivel = nivelHabilidad(h.id, e), recarga = e.definitiva ? ` (definitiva, se carga con ${e.recarga} turnos de tus barcos)` : e.recarga ? ` (recarga ${recargaReal(e, nivel)})` : '';
  return `<p><b>${e.nombre}</b>${recarga}: ${textoDe(e, nivel)}</p>`;
}).join('');

const imgMarca = (m: MarcaLider) => `<img class="marca" src="${iconoLider(m)}" alt="${TEXTO_MARCA[m]}." title="${TEXTO_MARCA[m]}">`;

/** Elige el equipo para la batalla `i`. Con `i` nulo, edita el equipo guardado `n` de la colección, o crea uno si no existe. */
function equipo(i: number | null, n = 0, salir: () => void = () => campana()) {
  const b = i === null ? null : CAMPANA[i];
  const mios = misHeroes();
  let elegidos: (string | null)[] = b ? [...progreso.equipo] : [...(progreso.equipos[n] ?? Array<null>(TAM_EQUIPO).fill(null))];
  let casilla: number | null = null;
  let visto = elegidos[0] ?? progreso.equipo[0];
  let filtro = '';

  /** Marca de líder de un personaje: sin líder elegido, quién puede serlo; con él, cuánto de su habilidad recibe cada uno. */
  const marca = (id: string) => {
    const lider = elegidos[0] ? HEROES[elegidos[0]] : null, es = (h: Heroe) => h.talentos.some((t) => t.lider);
    const m: MarcaLider | '' = !lider ? (es(HEROES[id]) ? 'lider' : '') : id === lider.id ? (es(lider) ? 'lider' : 'sin') : es(lider) ? afinidad(lider, HEROES[id]) : '';
    return m && imgMarca(m);
  };
  const tarjeta = (id: string | null, n: number) => {
    const h = id ? HEROES[id] : null;
    return `<button class="casilla ${h?.bando ?? 'vacia'}" data-a="casilla" data-n="${n}" aria-pressed="${n === casilla}">
      ${n === 0 ? '<span class="puesto">Líder</span>' : ''}
      ${h ? `<img src="${retratoUrl(h)}" alt=""><span class="datos">Nivel ${progreso.niveles[h.id]}<small>${misMejoras(h.id)}</small><small>${h.papel}</small>${marca(h.id)}</span><b>${h.nombre}</b>` : '<span>Añadir personaje</span>'}
    </button>`;
  };
  const ficha = () => {
    const h = HEROES[visto];
    return `<h2>${h.nombre}</h2>
      <small>${h.bando} · ${h.papel} · ${textoNivel(h)}</small>
      <small>${misMejoras(h.id)}</small>
      <small class="etiquetas">${h.etiquetas.join(' · ')}</small>
      ${estadisticas(h)}
      ${textosHabilidades(h)}`;
  };
  const panelLider = () => {
    const h = elegidos[0] ? HEROES[elegidos[0]] : null;
    if (!h) return '<div><b>Habilidad de líder</b><small>Elige un líder</small></div>';
    const t = h.talentos.find((x) => x.lider);
    return t
      ? `<img src="${iconoPasiva(t.id)}" alt=""><div><b>${t.nombre}</b><small>${textoDe(t, nivelHabilidad(h.id, t))}</small></div>`
      : `<div><b>Habilidad de líder</b><small>${h.nombre} no tiene</small></div>`;
  };

  /** Redibuja la pantalla y devuelve el foco al control que se acaba de usar. */
  function dibujar(foco: string) {
    const cuantos = elegidos.filter(Boolean).length, lleno = cuantos === TAM_EQUIPO, conEnergia = !b || puedeLuchar(progreso, Date.now());
    const ayuda = !conEnergia ? SIN_ENERGIA : casilla === null
      ? lleno ? 'Toca una casilla para cambiar a su personaje.' : 'Toca un personaje para añadirlo.'
      : elegidos[casilla] ? 'Elige un personaje, o tócala otra vez para vaciarla.' : 'Elige un personaje para la casilla.';
    const desplazado = pantalla.querySelector('.plantel')?.scrollTop ?? 0;
    pintar('seleccion', `
      <header>
        <button class="redondo" data-a="volver" aria-label="Volver">${ICONO_VOLVER}</button>
        <div><h1>${b ? 'Elige tu equipo' : `Equipo ${n + 1}`}</h1><p aria-live="polite">${ayuda}</p></div>
        ${b ? `<div class="rivales"><div><b>${b.nombre}</b><small>Enemigos de ${fuerzaEnemiga(b.nivel)}</small></div><b>VS</b>
          ${b.enemigos.map((id) => `<figure>${medallon(HEROES[id], HEROES[id].nombre, mejorasEnemigo(b.nivel).grado)}<span class="nivel">${b.nivel}</span></figure>`).join('')}</div>` : ''}
        <button class="redondo" data-a="inicio" aria-label="Inicio">${ICONO_INICIO}</button>
      </header>
      <section class="lateral" aria-label="Tus personajes">
        <div class="cuenta-equipo"><span>Equipo</span><b>${cuantos} de ${TAM_EQUIPO}</b></div>
        <div class="lider">${panelLider()}</div>
        ${selectFiltro(mios, filtro)}
        <ul class="plantel">${mios.filter((h) => pasa(h, filtro)).map((h) => {
          const n = elegidos.indexOf(h.id);
          return `<li><button class="heroe" data-a="heroe" data-id="${h.id}" aria-pressed="${n >= 0}">
            ${medallon(h)}${marca(h.id)}<span>${h.nombre}</span><small>Nivel ${progreso.niveles[h.id]} · ${ROMANOS[miembro(progreso, h.id).grado! - 1]}</small>${estrellas(miembro(progreso, h.id).estrellas!)}
            ${n >= 0 ? `<span class="puesto">${n === 0 ? 'Líder' : n + 1}</span>` : ''}
          </button></li>`;
        }).join('')}</ul>
      </section>
      <section class="tablero" aria-label="Tu equipo">
        ${elegidos.map(tarjeta).join('')}
        <aside class="ficha" tabindex="0" aria-label="Ficha del personaje">${ficha()}</aside>
        <button data-a="vaciar" ${cuantos ? '' : 'disabled'}>Vaciar equipo</button>
        ${b ? '<button data-a="elegir">Elegir equipo</button>' : `<button data-a="lider" ${elegidos.indexOf(visto) > 0 ? '' : 'disabled'}>Hacer líder</button>`}
        <button class="luchar" data-a="luchar" ${lleno && conEnergia ? '' : 'disabled'}>${b ? `Luchar<small>${progreso.pruebas ? 'Sin gasto' : COSTE_BATALLA} de energía</small>` : 'Guardar'}</button>
      </section>
      <dialog aria-labelledby="titulo-equipos">
        <h2 id="titulo-equipos">Elige un equipo</h2>
        ${progreso.equipos.length ? filasEquipos(progreso.equipos, 'cargar') : '<p>No tienes equipos guardados. Créalos en la pestaña Equipos de la colección.</p>'}
        <button data-a="cerrar">Cerrar</button>
      </dialog>`, {
      volver: salir,
      elegir: () => pantalla.querySelector('dialog')!.showModal(),
      cerrar: () => pantalla.querySelector('dialog')!.close(),
      cargar: (boton) => {
        elegidos = [...progreso.equipos[Number(boton.dataset.e)]];
        casilla = null;
        visto = elegidos[0]!;
        dibujar('[data-a=elegir]');
      },
      inicio,
      casilla: (boton) => {
        const n = Number(boton.dataset.n);
        if (n === casilla && elegidos[n]) elegidos[n] = null;
        else casilla = n === casilla ? null : n;
        visto = elegidos[n] ?? visto;
        dibujar(`[data-n="${n}"]`);
      },
      heroe: (boton) => {
        const id = boton.dataset.id!, puesto = elegidos.indexOf(id);
        visto = id;
        const destino = casilla ?? (puesto < 0 ? elegidos.indexOf(null) : -1);
        if (destino >= 0) {
          elegidos = colocar(elegidos, id, destino);
          casilla = null;
        }
        dibujar(`[data-id="${id}"]`);
      },
      vaciar: () => {
        elegidos = elegidos.map(() => null);
        casilla = null;
        dibujar('.heroe');
      },
      lider: () => {
        elegidos = colocar(elegidos, visto, 0);
        casilla = null;
        dibujar('[data-n="0"]');
      },
      luchar: () => {
        const completo = elegidos.filter((id) => id !== null);
        if (i === null) progreso.equipos[n] = completo;
        else progreso.equipo = completo;
        guardar();
        if (i === null) salir();
        else luchar(i);
      },
    });
    const lista = pantalla.querySelector('select')!;
    lista.onchange = () => {
      filtro = lista.value;
      dibujar('select');
    };
    pantalla.querySelector('.plantel')!.scrollTop = desplazado;
    pantalla.querySelector<HTMLElement>(foco)?.focus();
  }
  dibujar('[data-n="0"]');
}

/** Elige la escuadra para la batalla naval `i`, o la escuadrilla si es `aire`. Con `i` nulo, edita la escuadra guardada `n` de la colección, o crea una si no existe. */
function escuadra(i: number | null, n = 0, salir: () => void = () => campana(), aire = false) {
  const b = i === null ? null : CAMPANAS[aire ? 'aire' : 'mar'][i], cosa = aire ? 'aeronave' : 'barco', una = aire ? 'una aeronave' : 'un barco', tropa = aire ? 'escuadrilla' : 'escuadra';
  const lista = aire ? misAeronaves() : misBarcos(), puestoDe = aire ? puestoAereo : nombrePuesto;
  let elegidos: (string | null)[] = b ? [...(aire ? progreso.escuadrilla : progreso.flota)] : [...(progreso.escuadras[n] ?? progreso.flota.map(() => null))];
  let casilla: number | null = null;
  let filtro = '';
  let visto = elegidos[0] ?? progreso.flota[0];
  /** Todos los insignias tienen habilidad de líder. Con uno elegido, los demás barcos enseñan si la reciben. En el aire no hay líder. */
  const marca = (x: Barco) => (aire ? '' : x.insignia ? imgMarca('lider') : elegidos[0] ? imgMarca(afinidad(BARCOS[elegidos[0]], x)) : '');

  /** Redibuja la pantalla y devuelve el foco al control que se acaba de usar. */
  function dibujar(foco: string) {
    const cuantos = elegidos.filter(Boolean).length, lleno = cuantos === elegidos.length, conEnergia = !b || puedeLuchar(progreso, Date.now());
    const x = NAVES[visto], lider = !aire && elegidos[0] && BARCOS[elegidos[0]].talentos[0];
    const ayuda = !conEnergia ? SIN_ENERGIA : casilla === null
      ? lleno ? `Toca un puesto para cambiar su ${cosa}.` : `Toca ${una} para añadirl${aire ? 'a' : 'o'}.`
      : elegidos[casilla] ? `Elige ${una}, o toca otra vez el puesto para vaciarlo.` : casilla || aire ? `Elige ${una} para el puesto.` : 'Elige el buque insignia.';
    const desplazado = pantalla.querySelector('.plantel')?.scrollTop ?? 0;
    pintar(`seleccion ${aire ? 'aerea' : 'naval'}`, `
      <header>
        <button class="redondo" data-a="volver" aria-label="Volver">${ICONO_VOLVER}</button>
        <div><h1>${b ? `Elige tu ${tropa}` : `Escuadra ${n + 1}`}</h1><p aria-live="polite">${ayuda}</p></div>
        ${b ? `<div class="rivales"><div><b>${b.nombre}</b><small>Enemigos de ${fuerzaEnemiga(b.nivel)}</small></div><b>VS</b>
          ${b.enemigos.map((id) => `<figure>${medallon(unidad(id), unidad(id).nombre, mejorasEnemigo(b.nivel).grado)}<span class="nivel">${b.nivel}</span></figure>`).join('')}</div>` : ''}
        <button class="redondo" data-a="inicio" aria-label="Inicio">${ICONO_INICIO}</button>
      </header>
      <section class="lateral" aria-label="${aire ? 'Tus aeronaves' : 'Tus barcos'}">
        <div class="lider">${aire ? '<div><b>Alturas</b><small>Cada puesto sale a una altura. Quien ataca desde más arriba hace más daño.</small></div>' : lider ? `<img src="${iconoPasiva(lider.id)}" alt=""><div><b>${lider.nombre}</b><small>${textoDe(lider, nivelHabilidad(lider.id, lider))}</small></div>` : '<div><b>Habilidad de líder</b><small>Elige un buque insignia</small></div>'}</div>
        ${selectFiltro(lista, filtro)}
        <ul class="plantel">${lista.filter((x) => pasa(x, filtro) && (aire || casilla === null || !!x.insignia === !casilla)).map((x) => {
          const m = miembroBarco(progreso, x.id), puesto = elegidos.indexOf(x.id);
          return `<li><button class="heroe" data-a="barco" data-id="${x.id}" aria-pressed="${puesto >= 0}">
            ${medallon(x, '', m.grado)}${marca(x)}<span>${x.nombre}</span><small>Nivel ${m.nivel} · ${ROMANOS[m.grado! - 1]}</small>${estrellas(m.estrellas!)}
            ${puesto >= 0 ? `<span class="puesto">${puestoDe(puesto)}</span>` : ''}
          </button></li>`;
        }).join('') || `<li>${aire ? 'Ninguna aeronave' : 'Ningún barco'} con ese filtro.</li>`}</ul>
      </section>
      <section class="tablero" aria-label="Tu ${tropa}">
        ${elegidos.map((id, n) => {
          if (!id) return `<button class="casilla vacia" data-a="casilla" data-n="${n}" aria-pressed="${n === casilla}"><span class="puesto">${puestoDe(n)}</span><span>Añadir ${cosa}</span></button>`;
          const x = NAVES[id], m = miembroBarco(progreso, id);
          return `<button class="casilla ${x.bando}" data-a="casilla" data-n="${n}" aria-pressed="${n === casilla}">
            <span class="puesto">${puestoDe(n)}</span>
            <img src="${retratoUrl(x)}" alt=""><span class="datos">Nivel ${m.nivel}<small>${estrellas(m.estrellas!)}</small><small>${x.papel}</small>${marca(x)}</span><b>${x.nombre}</b>
          </button>`;
        }).join('')}
        <aside class="ficha" tabindex="0" aria-label="Ficha ${aire ? 'de la aeronave' : 'del barco'}"><h2>${x.nombre}</h2>
          <small>${x.insignia ? 'Buque insignia' : x.papel} · Capitán: ${HEROES[x.capitan].nombre}</small>
          <small class="etiquetas">${x.etiquetas.join(' · ')}</small>
          ${estadisticas(x, miembroBarco(progreso, x.id))}
          ${textosHabilidades(x)}</aside>
        <button data-a="vaciar" ${cuantos ? '' : 'disabled'}>Vaciar ${tropa}</button>
        ${b && !aire ? '<button data-a="elegir">Elegir escuadra</button>' : ''}
        <button class="luchar" data-a="luchar" ${lleno && conEnergia ? '' : 'disabled'}>${b ? `Luchar<small>${progreso.pruebas ? 'Sin gasto' : COSTE_BATALLA} de energía</small>` : 'Guardar'}</button>
      </section>
      <dialog aria-labelledby="titulo-escuadras">
        <h2 id="titulo-escuadras">Elige una escuadra</h2>
        ${progreso.escuadras.length ? filasEquipos(progreso.escuadras, 'cargar') : '<p>No tienes escuadras guardadas. Créalas en la pestaña Escuadras de la colección.</p>'}
        <button data-a="cerrar">Cerrar</button>
      </dialog>`, {
      volver: salir,
      elegir: () => pantalla.querySelector('dialog')!.showModal(),
      cerrar: () => pantalla.querySelector('dialog')!.close(),
      cargar: (boton) => {
        elegidos = [...progreso.escuadras[Number(boton.dataset.e)]];
        casilla = null;
        visto = elegidos[0]!;
        dibujar('[data-a=elegir]');
      },
      inicio,
      casilla: (boton) => {
        const n = Number(boton.dataset.n);
        if (n === casilla && elegidos[n]) elegidos[n] = null;
        else casilla = n === casilla ? null : n;
        visto = elegidos[n] ?? visto;
        dibujar(`[data-n="${n}"]`);
      },
      barco: (boton) => {
        visto = boton.dataset.id!;
        // El insignia solo va en el primer puesto, y los demás, en el resto. Con un puesto elegido, la lista ya solo enseña los que valen.
        const destino = casilla ?? (elegidos.includes(visto) ? -1 : elegidos.findIndex((e, n) => !e && (aire || !n === !!BARCOS[visto].insignia)));
        if (destino >= 0) elegidos = colocar(elegidos, visto, destino);
        casilla = null;
        dibujar(`[data-id="${visto}"]`);
      },
      vaciar: () => {
        elegidos = elegidos.map(() => null);
        casilla = null;
        dibujar('.heroe');
      },
      luchar: () => {
        const completa = elegidos.filter((id) => id !== null);
        if (i === null) progreso.escuadras[n] = completa;
        else if (aire) progreso.escuadrilla = completa;
        else progreso.flota = completa;
        guardar();
        if (i === null) salir();
        else luchar(i, aire ? 'aire' : 'mar');
      },
    });
    const desplegable = pantalla.querySelector('select')!;
    desplegable.onchange = () => {
      filtro = desplegable.value;
      dibujar('select');
    };
    pantalla.querySelector('.plantel')!.scrollTop = desplazado;
    pantalla.querySelector<HTMLElement>(foco)?.focus();
  }
  dibujar('[data-n="0"]');
}

const PESTANAS = ['Personajes', 'Equipos', 'Embarcaciones', 'Escuadras', 'Aeronaves'];
/** Lo que se está viendo en la colección. Dura la sesión: al volver del detalle sigue igual. */
const vista = { pestana: PESTANAS[0], filtro: '', filtroBarcos: '', criterio: 'Poder', descendente: true };

/** Colección: los personajes del jugador y su equipo. `volver` es la pantalla desde la que se abrió. */
function coleccion(volver: () => void, foco = '') {
  const enAire = vista.pestana === 'Aeronaves', mios = misHeroes(), barcos = enAire ? misAeronaves() : misBarcos(), deEscuadras = vista.pestana === 'Escuadras', deBarcos = vista.pestana === 'Embarcaciones' || deEscuadras || enAire;
  const guardados = deEscuadras ? progreso.escuadras : progreso.equipos;
  const barcosVistos = barcos.filter((x) => pasa(x, vista.filtroBarcos));
  const vistos = ordenar(mios.filter((h) => pasa(h, vista.filtro)), progreso, vista.criterio, vista.descendente);
  // La carta ya enseña el nivel y el grado: con esos criterios, la cifra es el poder.
  const cifra = vista.criterio.startsWith('Nivel') ? 'Poder' : vista.criterio;
  const galeria = () => `<ul class="galeria">${vistos.map((h, n) => `<li><button class="carta" data-a="ver" data-id="${h.id}" ${h.id === foco || (!foco && !n) ? 'data-foco' : ''}>
    <b>${h.nombre}</b>${medallon(h)}<span class="nivel">${progreso.niveles[h.id]}</span>${estrellas(miembro(progreso, h.id).estrellas!)}<small>${h.papel} · Grado ${ROMANOS[miembro(progreso, h.id).grado! - 1]}</small><small>${cifra} ${CRITERIOS[cifra](h, miembro(progreso, h.id))}</small>
    ${progreso.favoritos.includes(h.id) ? `<span class="favorito" role="img" aria-label="Favorito">${ICONO_FAVORITO}</span>` : ''}${mejorable(h.id) ? '<span class="puesto">Mejora</span>' : ''}
  </button></li>`).join('') || '<li>Ningún personaje con ese filtro.</li>'}</ul>`;
  const contenido = vista.pestana === 'Personajes' ? `<div class="orden">
      ${selectFiltro(mios, vista.filtro)}
      <select data-s="criterio" aria-label="Ordenar por">${Object.keys(CRITERIOS).map((c) => `<option ${c === vista.criterio ? 'selected' : ''}>${c}</option>`).join('')}</select>
      <button class="redondo" data-a="sentido" data-v="${vista.descendente ? 'descendente' : 'ascendente'}" aria-label="Orden ${vista.descendente ? 'descendente' : 'ascendente'}. Cambiar" title="Orden ${vista.descendente ? 'descendente' : 'ascendente'}">
        <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="${vista.descendente ? 'M7 4V20M3 16L7 20L11 16M14 6H21M14 12H19M14 18H17' : 'M7 20V4M3 8L7 4L11 8M14 6H17M14 12H19M14 18H21'}"/></svg></button>
    </div>${galeria()}`
    : vista.pestana === 'Equipos' || deEscuadras ? `${filasEquipos(guardados, 'editar', foco)}
      <button data-a="nuevo" ${guardados.length < EQUIPOS_MAX ? '' : 'disabled'}>${deEscuadras ? 'Nueva escuadra' : 'Nuevo equipo'}${guardados.length < EQUIPOS_MAX ? '' : `<small>Caben ${EQUIPOS_MAX}</small>`}</button>`
    : `<div class="orden">${selectFiltro(barcos, vista.filtroBarcos)}</div><ul class="galeria">${barcosVistos.map((x, n) => {
      const m = miembroBarco(progreso, x.id);
      return `<li><button class="carta" data-a="barco" data-id="${x.id}" ${x.id === foco || (!foco && !n) ? 'data-foco' : ''}>
    <b>${x.nombre}</b>${medallon(x, '', m.grado)}<span class="nivel">${m.nivel}</span>${estrellas(m.estrellas!)}<small>${x.insignia ? 'Insignia' : x.papel} · ${HEROES[x.capitan].nombre}</small><small>Poder ${poder(x, m)}</small>
    ${planosPara(x.id) ? '<span class="puesto">Mejora</span>' : ''}
  </button></li>`;
    }).join('') || `<li>${enAire ? 'Ninguna aeronave' : 'Ningún barco'} con ese filtro.</li>`}</ul>`;
  pintar('coleccion', `
    <header>
      <button class="redondo" data-a="volver" aria-label="Volver">${ICONO_VOLVER}</button>
      <div><h1>Colección</h1><p>${deEscuadras ? 'Toca una escuadra para cambiarla' : `Toca ${enAire ? 'una aeronave para ver su detalle y mejorarla' : `un ${deBarcos ? 'barco' : 'personaje'} para ver su detalle y mejorarlo`}`}</p></div>
      ${bolsa()}
      <b aria-live="polite">${deBarcos ? `${deEscuadras || barcosVistos.length === barcos.length ? '' : `${barcosVistos.length} de `}${barcos.length} ${enAire ? 'aeronaves' : 'barcos'}` : vistos.length === mios.length || vista.pestana !== 'Personajes' ? `${mios.length} personajes` : `${vistos.length} de ${mios.length} personajes`}</b>
      <button class="redondo" data-a="inicio" aria-label="Inicio">${ICONO_INICIO}</button>
    </header>
    <nav aria-label="Secciones">${PESTANAS.map((v) => `<button data-a="pestana" data-v="${v}" aria-pressed="${v === vista.pestana}">${v}</button>`).join('')}</nav>
    <section aria-label="${vista.pestana}">${contenido}</section>`, {
    volver: () => volver(),
    inicio,
    pestana: (boton) => {
      vista.pestana = boton.dataset.v!;
      vista.filtroBarcos = ''; // las embarcaciones y las aeronaves no tienen los mismos bandos ni papeles
      coleccion(volver);
      pantalla.querySelector<HTMLElement>('nav [aria-pressed=true]')?.focus();
    },
    sentido: () => {
      vista.descendente = !vista.descendente;
      coleccion(volver);
      pantalla.querySelector<HTMLElement>('[data-a=sentido]')?.focus();
    },
    editar: (boton) => (deEscuadras ? escuadra : equipo)(null, Number(boton.dataset.e), () => coleccion(volver, boton.dataset.e)),
    nuevo: () => (deEscuadras ? escuadra : equipo)(null, guardados.length, () => coleccion(volver, String(guardados.length - 1))),
    borrar: (boton) => {
      guardados.splice(Number(boton.dataset.e), 1);
      guardar();
      coleccion(volver);
      pantalla.querySelector<HTMLElement>('.fila-equipo, [data-a=nuevo]')?.focus();
    },
    ver: (boton) => detalle(boton.dataset.id!, vistos.map((h) => h.id), (id) => coleccion(volver, id)),
    barco: (boton) => detalleBarco(boton.dataset.id!, barcosVistos.map((x) => x.id), (id) => coleccion(volver, id)),
  });
  pantalla.querySelectorAll('select').forEach((lista, n) => {
    lista.onchange = () => {
      if (lista.dataset.s) vista.criterio = lista.value;
      else if (deBarcos) vista.filtroBarcos = lista.value;
      else vista.filtro = lista.value;
      coleccion(volver);
      pantalla.querySelectorAll('select')[n].focus();
    };
  });
}

/** Detalle de un personaje. Las flechas recorren `ids`, la lista que se estaba viendo en la colección. */
/** Por qué la habilidad `i` no puede subir más por ahora, o '' si puede. */
function frenoHabilidad(id: string, i: number, nivel: number) {
  if (nivel >= HABILIDAD_MAX) return 'Máximo';
  if (nivel < topeHabilidad(progreso, id, i)) return '';
  const pide = nivelParaHabilidad(nivel + 1), barco = NAVES[id];
  if (barco && i === delCapitan(id)) {
    // Solo lo que le falta al capitán: el nivel, las estrellas o las dos cosas.
    const falta = [progreso.niveles[barco.capitan] < pide && `al nivel ${pide}`, (progreso.estrellas[barco.capitan] ?? 1) <= nivel && `con ${nivel + 1} estrellas`].filter(Boolean);
    return `Pide a ${HEROES[barco.capitan].nombre} ${falta.join(' y ')}`;
  }
  return `Pide el nivel ${pide} ${AERONAVES[id] ? 'de la aeronave' : barco ? 'del barco' : 'del personaje'}`;
}
/** Las habilidades del detalle con su nivel, y debajo la elegida con el botón de mejorarla. En un barco, la que depende del capitán lo lleva al lado. */
function panelHabilidades(id: string, habilidades: string[][], elegida: number) {
  const niveles = progreso.habilidades[id] ?? [], nivel = niveles[elegida] ?? 0, freno = frenoHabilidad(id, elegida, nivel), h = habilidadesDe(unidad(id))[elegida];
  const capitan = NAVES[id] && HEROES[NAVES[id].capitan];
  return `<div class="izquierda"><ul class="habilidades">${habilidades.map(([icono, nombre, tipo], i) => `<li><button data-a="habilidad" data-n="${i}" aria-pressed="${i === elegida}">
      <span class="icono"><img src="${icono}" alt=""><b class="niv">${niveles[i] ?? 0}</b></span><span><b>${nombre}</b><small>${tipo} · ${(niveles[i] ?? 0) >= HABILIDAD_MAX ? 'Nivel máximo' : `Nivel ${niveles[i] ?? 0}`}</small></span>
      ${capitan && i === delCapitan(id) ? `<span class="capitan" title="Sube con el nivel y las estrellas de ${capitan.nombre}"><img src="${medallonUrl(capitan)}" alt="Depende de ${capitan.nombre}, de nivel ${progreso.niveles[capitan.id]} y ${progreso.estrellas[capitan.id] ?? 1} estrellas"><b class="niv">${progreso.niveles[capitan.id]}</b></span>` : ''}
    </button></li>`).join('')}</ul>
      <div class="elegida" aria-live="polite"><h2>${habilidades[elegida][1]}</h2><small>${habilidades[elegida][2]}</small><p>${habilidades[elegida][3]}</p>
        <button class="${!freno && progreso.oro >= costeHabilidad(h, nivel) ? 'lista' : ''}" data-a="mejorar">${freno || `Mejorar: ${costeHabilidad(h, nivel)} de oro`}</button>
        <p class="mejora">Nivel ${nivel} de ${HABILIDAD_MAX}.</p>
        <ol class="mejoras">${Array.from({ length: HABILIDAD_MAX }, (_, k) => {
          const tipo = tipoMejora(h, k + 1);
          return `<li class="${tipo} ${k < nivel ? 'hecha' : k === nivel ? 'proxima' : ''}">${tipo === 'normal' ? '' : `<b>Mejora ${tipo}</b>`}<span>${mejoraDe(h, k + 1)}</span>${k < nivel ? '<span class="solo-lectores">Conseguida</span>' : ''}</li>`;
        }).join('')}</ol></div></div>`;
}
/** Sube la habilidad `i` y devuelve lo que hay que contarle al jugador. */
function mejorarHabilidad(id: string, i: number) {
  const h = habilidadesDe(unidad(id))[i], nombre = h.nombre, nivel = progreso.habilidades[id]?.[i] ?? 0, freno = frenoHabilidad(id, i, nivel);
  if (alLograr(subirHabilidad(progreso, id, i), 'ui-mejora')) return `${nombre} sube al nivel ${nivel + 1}. ${mejoraDe(h, nivel + 1)}`;
  return freno === 'Máximo' ? `${nombre} ya está al nivel máximo.` : freno ? `${freno}.` : `Cuesta ${costeHabilidad(h, nivel)} de oro y tienes ${progreso.oro}. Lo da cualquier batalla.`;
}

function detalle(id: string, ids: string[], volver: (id: string) => void, elegida = 1, foco = '[data-a=volver]', aviso = '') {
  const h = HEROES[id], n = ids.indexOf(id), m = miembro(progreso, id) as Required<ReturnType<typeof miembro>>;
  const fragmentos = progreso.fragmentos[id] ?? 0, costeEstrella = FRAGMENTOS[m.estrellas - 1];
  const topeNivel = Math.min(NIVEL_MAX, progreso.jugador), pagaNivel = m.nivel < topeNivel && progreso.oro >= costeNivel(m.nivel), pagaEstrella = m.estrellas < ESTRELLAS_MAX && fragmentos >= costeEstrella;
  /** Guarda y redibuja con el resultado de una mejora, dejando el foco en el botón que se pulsó. */
  const mejorar = (boton: string, texto: string) => {
    guardar();
    detalle(id, ids, volver, elegida, boton, texto);
  };
  const hueco = (t: number) => {
    const p = PIEZAS[t], puesta = m.puestas.includes(t), coste = costePieza(m.grado), tengo = progreso.piezas[indicePieza(m.grado, t)], paga = !puesta && tengo >= coste;
    return `<button class="hueco ${paga ? 'lista' : ''}" data-a="pieza" data-t="${t}" aria-pressed="${puesta}" aria-label="${p.nombre}, ${p.grados[m.grado - 1]}: ${puesta ? 'puesta' : `tienes ${tengo} de ${coste}`}">
      <img src="${iconoPieza(t, m.grado)}" alt="">${puesta ? '' : `<small>${tengo}/${coste}</small>`}</button>`;
  };
  const habilidades = [
    [iconoBasico(h.id), h.basica.nombre, 'Básica', textoDe(h.basica, m.habilidades[0])],
    ...h.especiales.map((e, i) => [iconoHabilidad(e.id), e.nombre, `Especial · Recarga ${recargaReal(e, m.habilidades[i + 1] ?? 0)}`, textoDe(e, m.habilidades[i + 1])]),
    ...h.talentos.map((t, i) => [iconoPasiva(t.id), t.nombre, t.lider ? 'Líder' : 'Pasiva', textoDe(t, m.habilidades[1 + h.especiales.length + i])]),
  ];
  const ir = (paso: number, boton: string) => () => detalle(ids[(n + paso + ids.length) % ids.length], ids, volver, elegida, `[data-a=${boton}]`);
  pintar('detalle', `
    <header>
      <button class="redondo" data-a="volver" aria-label="Volver a la colección">${ICONO_VOLVER}</button>
      <div><h1>${h.nombre}</h1><p class="chapas"><span class="${h.bando}">${h.bando}</span><span class="papel"><img src="${iconoPapel(h.papel)}" alt="">${h.papel}</span>${h.talentos.some((t) => t.lider) ? '<span>Líder</span>' : ''}${h.etiquetas.map((e) => `<span>${e}</span>`).join('')}</p></div>
      ${bolsa()}
      <button class="redondo favorito" data-a="favorito" aria-pressed="${progreso.favoritos.includes(id)}" aria-label="Favorito" title="Los favoritos salen los primeros en la colección">${ICONO_FAVORITO}</button>
      <button class="redondo" data-a="inicio" aria-label="Inicio">${ICONO_INICIO}</button>
    </header>
    ${panelHabilidades(id, habilidades, elegida)}
    <figure class="retrato ${h.bando}"><img src="${retratoUrl(h)}" alt="">
      <div class="cima">
        <button class="${pagaEstrella ? 'lista' : ''}" data-a="estrella">${estrellas(m.estrellas)}<small>${m.estrellas < ESTRELLAS_MAX ? `Fragmentos ${fragmentos}/${costeEstrella}` : 'Máximo'}</small></button>
      </div>
      <button class="dial" data-a="grado" aria-label="Equipo de grado ${ROMANOS[m.grado - 1]}, ${GRADOS[m.grado - 1][1]}"><img src="${aroUrl(m.grado)}" alt=""><b>${ROMANOS[m.grado - 1]}</b></button>
      <div class="huecos">${PIEZAS.map((_, t) => hueco(t)).join('')}</div>
      <p class="aviso" aria-live="polite">${aviso}</p>
      <figcaption>
        <button class="redondo" data-a="anterior" aria-label="Personaje anterior" ${ids.length > 1 ? '' : 'disabled'}>${ICONO_VOLVER}</button>
        <button class="${pagaNivel ? 'lista' : ''}" data-a="nivel"><b>Nivel ${m.nivel}</b><small>${m.nivel >= NIVEL_MAX ? 'Máximo' : m.nivel >= topeNivel ? 'Tope de tu nivel de jugador' : `Subir: ${costeNivel(m.nivel)} de oro`}</small></button>
        <button class="redondo siguiente" data-a="siguiente" aria-label="Personaje siguiente" ${ids.length > 1 ? '' : 'disabled'}>${ICONO_VOLVER}</button>
      </figcaption></figure>
    <section class="ficha" aria-label="Estadísticas y descripción">
      ${estadisticas(h)}
      <div class="historia"><h2>${h.nombre}</h2><p>${h.descripcion}</p></div>
    </section>`, {
    volver: () => volver(id),
    inicio,
    habilidad: (boton) => detalle(id, ids, volver, Number(boton.dataset.n), `[data-n="${boton.dataset.n}"]`),
    mejorar: () => mejorar('[data-a=mejorar]', mejorarHabilidad(id, elegida)),
    grado: () => detalle(id, ids, volver, elegida, '[data-a=grado]', `Equipo de grado ${ROMANOS[m.grado - 1]} (${GRADOS[m.grado - 1][1]}). ` +
      `Lleva ${m.puestas.length} de ${PIEZAS.length} piezas${m.grado < GRADO_MAX ? `: complétalas para subir al grado ${ROMANOS[m.grado]}.` : '. Es el grado máximo.'}`),
    favorito: () => {
      const era = progreso.favoritos.includes(id);
      progreso.favoritos = era ? progreso.favoritos.filter((f) => f !== id) : [...progreso.favoritos, id];
      mejorar('[data-a=favorito]', era ? `${h.nombre} ya no es favorito.` : `${h.nombre} es favorito: sale de los primeros en la colección.`);
    },
    anterior: ir(-1, 'anterior'),
    siguiente: ir(1, 'siguiente'),
    nivel: () => mejorar('[data-a=nivel]', alLograr(subirNivel(progreso, id), 'ui-mejora') ? `${h.nombre} sube al nivel ${m.nivel + 1}.`
      : m.nivel >= NIVEL_MAX ? 'Ya está en el nivel máximo.' : m.nivel >= topeNivel ? `Ningún personaje pasa de tu nivel de jugador, que es el ${progreso.jugador}. Sube con la experiencia de las batallas.` : `Cuesta ${costeNivel(m.nivel)} de oro y tienes ${progreso.oro}. Lo da cualquier batalla.`),
    estrella: () => mejorar('[data-a=estrella]', alLograr(subirEstrella(progreso, id), 'ui-mejora') ? `${h.nombre} asciende a ${m.estrellas + 1} estrellas: más vida y más ataque.`
      : m.estrellas >= ESTRELLAS_MAX ? 'Ya tiene todas las estrellas.'
      : `Necesitas ${costeEstrella} fragmentos de ${h.nombre} y tienes ${fragmentos}. ${dondeSeGana((i) => CAMPANA[i].enemigos.includes(id))} También salen en los sobres de la tienda.`),
    pieza: (boton) => {
      const t = Number(boton.dataset.t), p = PIEZAS[t], pieza = p.grados[m.grado - 1], puesta = `${pieza} (${p.nombre.toLowerCase()}): ${p.da}.`;
      const texto = m.puestas.includes(t) ? `Lleva ${puesta}`
        : !alLograr(ponerPieza(progreso, id, t), 'ui-equipar') ? `${pieza} (${p.nombre.toLowerCase()}, ${p.da}): necesitas ${costePieza(m.grado)} y tienes ${progreso.piezas[indicePieza(m.grado, t)]}. ${dondeSeGana((i) => recompensa(CAMPANA[i], i, CAMPANA.length).grado === m.grado)}`
        : progreso.grados[id] > m.grado ? `Equipamiento completo: ${h.nombre} pasa al grado ${ROMANOS[m.grado]}.` : `Se pone ${puesta}`;
      mejorar(`[data-t="${t}"]`, texto);
    },
  });
  pantalla.querySelector<HTMLElement>(foco)?.focus();
}

/** Detalle de un barco o de una aeronave: como el de un personaje, sin piezas, que son las de su capitán. */
function detalleBarco(id: string, ids: string[], volver: (id: string) => void, elegida = 1, foco = '[data-a=volver]', aviso = '') {
  const x = NAVES[id], aire = id in AERONAVES, capitan = HEROES[x.capitan], n = ids.indexOf(id), m = miembroBarco(progreso, id) as Required<ReturnType<typeof miembroBarco>>;
  const planos = progreso.planos[id] ?? 0, costeEstrella = FRAGMENTOS[m.estrellas - 1], topeNivel = progreso.niveles[x.capitan];
  const pagaNivel = m.nivel < topeNivel && progreso.oro >= costeNivel(m.nivel);
  const mejorar = (boton: string, texto: string) => {
    guardar();
    detalleBarco(id, ids, volver, elegida, boton, texto);
  };
  const habilidades = [
    [iconoBasico(x.id), x.basica.nombre, 'Básica', textoDe(x.basica, m.habilidades[0])],
    ...x.especiales.map((e, i) => [iconoHabilidad(e.id), e.nombre, e.definitiva ? `Definitiva · Se carga con ${e.recarga} turnos de tus barcos` : `Especial · Recarga ${recargaReal(e, m.habilidades[i + 1] ?? 0)}`, textoDe(e, m.habilidades[i + 1])]),
    ...x.talentos.map((t, i) => [iconoPasiva(t.id), t.nombre, t.lider ? 'Líder' : 'Refuerzo', textoDe(t, m.habilidades[1 + x.especiales.length + i])]),
  ];
  const ir = (paso: number, boton: string) => () => detalleBarco(ids[(n + paso + ids.length) % ids.length], ids, volver, elegida, `[data-a=${boton}]`);
  pintar('detalle', `
    <header>
      <button class="redondo" data-a="volver" aria-label="Volver a la colección">${ICONO_VOLVER}</button>
      <div><h1>${x.nombre}</h1><p class="chapas"><span class="papel"><img src="${iconoPapel(x.papel)}" alt="">${x.papel}</span>${x.insignia ? '<span>Buque insignia</span>' : ''}<span>Capitán: ${capitan.nombre}</span>${x.etiquetas.map((e) => `<span>${e}</span>`).join('')}</p></div>
      ${bolsa()}
      <button class="redondo" data-a="inicio" aria-label="Inicio">${ICONO_INICIO}</button>
    </header>
    ${panelHabilidades(id, habilidades, elegida)}
    <figure class="retrato ${x.bando}"><img src="${retratoUrl(x)}" alt="">
      <div class="cima">
        <button class="${planosPara(id) ? 'lista' : ''}" data-a="estrella">${estrellas(m.estrellas)}<small>${m.estrellas < ESTRELLAS_MAX ? `Planos ${planos}/${costeEstrella}` : 'Máximo'}</small></button>
      </div>
      <p class="aviso" aria-live="polite">${aviso}</p>
      <figcaption>
        <button class="redondo" data-a="anterior" aria-label="${aire ? 'Aeronave' : 'Barco'} anterior">${ICONO_VOLVER}</button>
        <button class="${pagaNivel ? 'lista' : ''}" data-a="nivel"><b>Nivel ${m.nivel}</b><small>${m.nivel >= NIVEL_MAX ? 'Máximo' : m.nivel >= topeNivel ? 'Tope del nivel de su capitán' : `Subir: ${costeNivel(m.nivel)} de oro`}</small></button>
        <button class="redondo siguiente" data-a="siguiente" aria-label="${aire ? 'Aeronave' : 'Barco'} siguiente">${ICONO_VOLVER}</button>
      </figcaption></figure>
    <section class="ficha" aria-label="Estadísticas y descripción">
      ${estadisticas(x, m)}
      <div class="historia"><h2>${x.nombre}</h2><p>${x.descripcion}</p>
        <p>${aire ? 'La' : 'Lo'} manda ${capitan.nombre}, de nivel ${topeNivel} y grado ${ROMANOS[m.grado - 1]}. ${aire ? 'La aeronave' : 'El barco'} lleva el equipamiento de su capitán y no pasa de su nivel.</p></div>
    </section>`, {
    volver: () => volver(id),
    inicio,
    habilidad: (boton) => detalleBarco(id, ids, volver, Number(boton.dataset.n), `[data-n="${boton.dataset.n}"]`),
    mejorar: () => mejorar('[data-a=mejorar]', mejorarHabilidad(id, elegida)),
    anterior: ir(-1, 'anterior'),
    siguiente: ir(1, 'siguiente'),
    nivel: () => mejorar('[data-a=nivel]', alLograr(subirNivelBarco(progreso, id), 'ui-mejora') ? `${x.nombre} sube al nivel ${m.nivel + 1}.`
      : m.nivel >= NIVEL_MAX ? 'Ya está en el nivel máximo.' : m.nivel >= topeNivel ? `${aire ? 'Ninguna aeronave' : 'Ningún barco'} pasa del nivel de su capitán: ${capitan.nombre} tiene el ${topeNivel}.` : `Cuesta ${costeNivel(m.nivel)} de oro y tienes ${progreso.oro}. Lo da cualquier batalla.`),
    estrella: () => mejorar('[data-a=estrella]', alLograr(subirEstrellaBarco(progreso, id), 'ui-mejora') ? `${x.nombre} asciende a ${m.estrellas + 1} estrellas: más vida y más ataque.`
      : m.estrellas >= ESTRELLAS_MAX ? 'Ya tiene todas las estrellas.'
      : `Necesitas ${costeEstrella} planos de ${x.nombre} y tienes ${planos}. Los deja ${capitan.nombre} al caer derrotado. ${dondeSeGana((i) => CAMPANA[i].enemigos.includes(x.capitan))}${aire ? ' También se ganan en la campaña aérea.' : ''}`),
  });
  pantalla.querySelector<HTMLElement>(foco)?.focus();
}

/** Una carta recién sacada de un sobre. La rareza va escrita, no solo en el color. */
function naipe(c: Carta, n: number) {
  const [icono, nombre] = 'heroe' in c ? [medallonUrl(HEROES[c.heroe]), `Fragmentos de ${HEROES[c.heroe].nombre}`] : [iconoPieza(c.tipo, c.grado), PIEZAS[c.tipo].grados[c.grado - 1]];
  return `<li class="naipe r${c.rareza}" style="--n:${n}"><small>${RAREZAS[c.rareza]}</small><img src="${icono}" alt=""><b>×${c.cantidad}</b><span>${nombre}</span></li>`;
}

/** La tienda de sobres. `abierto` es el sobre que se acaba de abrir, con sus cartas, que se enseñan en un diálogo. */
function tienda(volver: () => void, abierto?: { sobre: Sobre; cartas: Carta[] }) {
  const ahora = Date.now();
  const precio = (s: Sobre) => (s === SOBRE_GRATIS && hayGratis(progreso, ahora) ? 'Gratis hoy' : `${s.precio} ${s.moneda === 'oro' ? 'de oro' : 'gemas'}`);
  const boton = (s: Sobre, texto: string, extra = '') => `<button class="principal" data-a="abrir" data-id="${s.id}" ${extra} ${puedeAbrir(progreso, s, ahora) ? '' : 'disabled'}>${progreso.jugador < s.nivel ? `Nivel de jugador ${s.nivel}` : texto}</button>`;
  pintar('tienda', `
    <header>
      <button class="redondo" data-a="volver" aria-label="Volver">${ICONO_VOLVER}</button>
      <div><h1>Tienda</h1><p>Cada carta trae fragmentos de un personaje o piezas de equipo. El oro lo dan las batallas; las gemas, las batallas y sus estrellas.</p></div>
      ${bolsa()}
      <button class="redondo" data-a="inicio" aria-label="Inicio">${ICONO_INICIO}</button>
    </header>
    <ul class="sobres">${SOBRES.map((s, n) => `<li class="${s.id}">
      <span class="dibujo" aria-hidden="true"></span>
      <h2>${s.nombre}</h2>
      <b>${s.cartas} cartas</b>
      <dl>${RAREZAS.map((r, i) => `<div class="r${i}"><dt>${r}</dt><dd>${s.pesos[i]}%</dd></div>`).join('')}</dl>
      ${boton(s, precio(s), n ? '' : 'data-foco')}
    </li>`).join('')}</ul>
    <small>Probabilidad de cada carta. La mitad son fragmentos y la mitad piezas, de los grados que ya da la campaña. Solo salen fragmentos de personajes a los que todavía les sirven. El sobre de bronce es gratis una vez al día.</small>
    <dialog class="apertura" aria-labelledby="titulo-apertura">${abierto ? `
      <h2 id="titulo-apertura">${abierto.sobre.nombre}</h2>
      <ul class="naipes">${abierto.cartas.map(naipe).join('')}</ul>
      <div class="fila">${boton(abierto.sobre, `Abrir otro: ${precio(abierto.sobre)}`)}<button data-a="cerrar">Recoger</button></div>` : ''}
    </dialog>`, {
    volver,
    inicio,
    cerrar: () => tienda(volver),
    abrir: (b) => {
      const sobre = SOBRES.find((s) => s.id === b.dataset.id)!, cartas = abrirSobre(progreso, sobre, Date.now());
      if (!cartas) return tienda(volver);
      suena('ui-monedas');
      guardar();
      sonarCartas(cartas.map((c) => c.rareza));
      tienda(volver, { sobre, cartas });
    },
  });
  if (!abierto) return;
  const dialogo = pantalla.querySelector('dialog')!;
  // Con Escape también se recogen las cartas: ya están guardadas.
  dialogo.onclose = () => tienda(volver);
  dialogo.showModal();
  dialogo.querySelector<HTMLElement>('[data-a=cerrar]')!.focus();
}

/** ¿Se ha publicado otra versión con esta pestaña abierta? El nombre del programa cambia en cada una. */
async function anticuado() {
  try {
    const r = await fetch('./', { cache: 'no-store', signal: AbortSignal.timeout(3000) });
    return r.ok && !(await r.text()).includes(import.meta.url.split('/').at(-1)!);
  } catch { return false; } // sin conexión se juega con lo que haya
}

/** `recargada`: la página ya se ha recargado para esta batalla, y no se vuelve a mirar. */
async function luchar(i: number, donde: Frente = 'tierra', recargada = false) {
  const b = CAMPANAS[donde][i];
  musica(b.escenario);
  pantalla.className = 'hud';
  pantalla.onclick = null;
  pantalla.innerHTML = '<p class="hud-carga" role="status">Preparando la batalla…</p>';
  // El programa viejo pediría los modelos nuevos, y sus gestos y efectos no casarían: se recarga y se vuelve a esta batalla. Si no se puede guardar, recargar borraría el progreso.
  if (import.meta.env.PROD && seGuarda && !recargada && (await anticuado())) {
    sessionStorage.setItem(PENDIENTE, JSON.stringify([i, donde]));
    location.reload();
    return;
  }
  try {
    const { combatir } = await import('./batalla/batalla.ts');
    await combatir({
      nombre: `Batalla ${i + 1}: ${b.nombre}`,
      aliados: { tierra: equipoDe, mar: flotaDe, aire: escuadrillaDe }[donde](progreso),
      enemigos: enemigosDe(b),
      frente: donde,
      campo: b.escenario,
      hud: pantalla,
      alTerminar: (victoria, bajas) => resultado(i, victoria, bajas, donde),
    });
  } catch (e) {
    console.error(e);
    pintar('centro', `
      <h1>Sin batalla</h1>
      <p>No se ha podido cargar. Comprueba la conexión y recarga la página. Si sigue fallando, puede que tu navegador no admita gráficos 3D (WebGL).</p>
      <div class="fila"><button class="principal" data-a="repetir" data-foco>Reintentar</button><button data-a="campana">Campaña</button></div>`, {
      repetir: () => void luchar(i, donde),
      campana: () => campana(),
    });
  }
}

/** Una casilla del recuadro de recompensas: icono, cantidad y nombre. */
const premiado = (icono: string, cuanto: number, nombre: string) => `<li><img src="${icono}" alt=""><b>${cuanto}</b><small>${nombre}</small></li>`;

function resultado(i: number, victoria: boolean, bajas: number, donde: Frente) {
  const cambios = victoria ? ganar(progreso, i, bajas, Date.now(), donde) : null, n = estrellasPorBajas(bajas), batallas = CAMPANAS[donde];
  if (cambios) guardar();
  const ultima = i === batallas.length - 1;
  /** La siguiente batalla puede pedir más nivel de jugador del que hay. */
  const haySiguiente = victoria && !ultima && progreso.jugador >= nivelPedido(batallas[i + 1]);
  fanfarria(victoria);
  pintar('centro', `
    ${victoria ? `<div class="arco estrellas" role="img" aria-label="${n} de ${ESTRELLAS_BATALLA} estrellas">${[1, 2, 3].map((e) => (e <= n ? '<span>★</span>' : '<i>★</i>')).join('')}</div>` : ''}
    <h1>${victoria ? `Victoria ${VICTORIAS[n].toLowerCase()}` : 'Derrota'}</h1>
    ${cambios?.premio ? `${medallon(HEROES[cambios.premio])}<p><b>${HEROES[cambios.premio].nombre}</b> se une a tu equipo.</p>` : ''}
    ${cambios ? `<section class="recompensas" aria-label="Recompensas"><h2>Recompensas</h2><ul>
      ${premiado(iconoOro, cambios.oro, 'Oro')}
      ${premiado(iconoGema, cambios.gemas, 'Gemas')}
      ${premiado(iconoExperiencia, cambios.experiencia, 'Experiencia')}
      ${PIEZAS.map((p, t) => premiado(iconoPieza(t, cambios.grado), cambios.cantidad, p.grados[cambios.grado - 1])).join('')}
      ${cambios.fragmentos.map((id) => premiado(medallonUrl(HEROES[id]), FRAGMENTOS_POR_VICTORIA, `Fragmentos de ${HEROES[id].nombre}`)).join('')}
      ${cambios.planos.map((id) => premiado(medallonUrl(NAVES[id]), FRAGMENTOS_POR_VICTORIA, `Planos de ${NAVES[id].nombre}`)).join('')}
    </ul></section>` : ''}
    ${cambios?.subidas ? `<p><b>Subes al nivel de jugador ${progreso.jugador}.</b> Tus personajes ya pueden llegar a ese nivel.</p>` : ''}
    ${victoria && !cambios ? `<p>Sin energía no hay botín. ${SIN_ENERGIA}</p>` : ''}
    ${victoria && ultima ? `<p>Has completado la campaña ${{ tierra: 'de la versión piloto', mar: 'naval', aire: 'aérea' }[donde]}. ¡Gracias por jugar!</p>` : ''}
    ${victoria ? '' : donde === 'aire' ? '<p>Prueba otra escuadrilla u otro orden, que decide a qué altura sale cada una, o sube de nivel a tus aeronaves en la colección.</p>' : donde === 'mar' ? '<p>Prueba otra escuadra u otro buque insignia, o sube de nivel a tus barcos en la colección.</p>' : '<p>Prueba otro equipo u otro líder, o repite una batalla anterior para ganar oro, fragmentos y piezas con los que mejorar a tus personajes.</p>'}
    <div class="fila">
      ${haySiguiente ? '<button class="principal" data-a="siguiente" data-foco>Siguiente batalla</button>' : ''}
      <button data-a="repetir" ${victoria ? '' : 'class="principal" data-foco'}>${victoria ? 'Repetir' : 'Reintentar'}</button>
      <button data-a="campana" ${victoria && !haySiguiente ? 'data-foco' : ''}>Campaña</button>
      <button data-a="coleccion">Mejorar personajes</button>
      <button data-a="tienda">Tienda</button>
    </div>`, {
    coleccion: () => coleccion(campana),
    tienda: () => tienda(campana),
    siguiente: () => elegirTropa(i + 1, donde),
    repetir: () => elegirTropa(i, donde),
    campana: () => campana(),
  });
}

inicio();
const pendiente = seGuarda && sessionStorage.getItem(PENDIENTE);
if (pendiente) {
  sessionStorage.removeItem(PENDIENTE);
  const [i, donde] = JSON.parse(pendiente);
  // La versión anterior guardaba si era en el mar (true o false) en vez del frente.
  void luchar(i, donde === true ? 'mar' : donde || 'tierra', true);
}
