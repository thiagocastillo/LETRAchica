'use strict';

const NOMBRE = 'Letra chica';

/* ================= utilidades ================= */
const $app = document.getElementById('app');
const $print = document.getElementById('print-area');
const SVGNS = 'http://www.w3.org/2000/svg';

// Crea elementos de forma segura (nunca interpreta HTML de los casos).
function h(tag, attrs, ...hijos) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (k === 'class') el.className = v;
    else if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else if (v !== false && v != null) el.setAttribute(k, v);
  }
  for (const c of hijos.flat(Infinity)) {
    if (c == null || c === false) continue;
    el.append(c.nodeType ? c : document.createTextNode(c));
  }
  return el;
}

const ICONOS = {
  cuerpos: 'M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z',
  archivo: 'M7 3h8l4 4v13a1 1 0 0 1-1 1H7a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1z M15 3v4h4 M9 12h6 M9 16h6',
  personas: 'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8z M4 21c0-4 3.6-7 8-7s8 3 8 7',
  cuaderno: 'M6 3h11a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H6z M6 3v18 M10 8h5 M10 12h5',
  llave: 'M12 8a4 4 0 1 1-8 0 4 4 0 0 1 8 0z M11 11l9 9 M16 16l2-2 M18.5 18.5l2-2',
  sonido: 'M4 9v6h4l5 4V5L8 9z M16 9a4 4 0 0 1 0 6 M18.5 6.5a8 8 0 0 1 0 11',
  silencio: 'M4 9v6h4l5 4V5L8 9z M17 9l5 6 M22 9l-5 6',
  cerrar: 'M5 5l14 14 M19 5L5 19',
  candado: 'M6 11h12v9H6z M8 11V8a4 4 0 0 1 8 0v3',
  borrar: 'M21 5H9l-6 7 6 7h12z M12 9.5l5 5 M17 9.5l-5 5',
  pin: 'M12 16v6 M8 3h8l-1.2 6.2L18 13v3H6v-3l3.2-3.8z',
  luz: 'M9 18h6 M10 21h4 M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z',
  luzoff: 'M9 18h6 M10 21h4 M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z M4 4l16 16',
};
function icono(nombre) {
  const s = document.createElementNS(SVGNS, 'svg');
  s.setAttribute('viewBox', '0 0 24 24');
  s.setAttribute('class', 'ico');
  s.setAttribute('aria-hidden', 'true');
  for (const d of ICONOS[nombre].split(' M').map((x, i) => (i ? 'M' + x : x))) {
    const p = document.createElementNS(SVGNS, 'path');
    p.setAttribute('d', d);
    s.append(p);
  }
  return s;
}

const normalizar = s => String(s).trim().toLowerCase()
  .normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]/g, '');

const getJSON = async url => {
  const r = await fetch(url);
  if (!r.ok) throw new Error(url + ' → ' + r.status);
  return r.json();
};

const mmss = ms => {
  const s = Math.max(0, Math.ceil(ms / 1000));
  return String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0');
};
const hash = txt => { let x = 0; for (const c of txt) x = (x * 31 + c.charCodeAt(0)) % 9973; return x; };
const ROMANOS = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV'];
const romano = n => ROMANOS[n - 1] || String(n);
const nroExpte = caso => caso.id.replace('caso-', '');
const iniciales = nombre => nombre.split(/\s+/).filter(Boolean).slice(0, 2).map(p => p[0]).join('').toUpperCase();
const _mq = matchMedia('(prefers-reduced-motion: reduce)');
let reducirMovimiento = _mq.matches;
_mq.addEventListener?.('change', e => { reducirMovimiento = e.matches; });

/* ================= progreso (localStorage) ================= */
const CLAVE = 'casos-policiales-v2';
const leerTodo = () => { try { return JSON.parse(localStorage.getItem(CLAVE)) || {}; } catch { return {}; } };
function progreso(id) {
  return { resueltos: [], secretos: [], ayudas: {}, abierto: {}, bloqueos: {}, vistas: [], notas: '', resuelto: false, ...(leerTodo()[id] || {}) };
}
function guardar(id, cambios) {
  const todo = leerTodo();
  todo[id] = { ...progreso(id), ...cambios };
  localStorage.setItem(CLAVE, JSON.stringify(todo));
  Nube.programar();
}
const reiniciar = id => { const t = leerTodo(); delete t[id]; localStorage.setItem(CLAVE, JSON.stringify(t)); Nube.programar(); };

/* ================= partida en la nube (opcional): un código, sin cuentas =================
   El juego anda igual sin conexión; la nube solo copia el progreso para retomarlo desde otro celular. */
const Nube = {
  URL: 'https://mkahqsvhdoebfifnvsgi.supabase.co',
  KEY: 'sb_publishable_f6KzquB_CJ4gERgkGwKJxg_VaNSxiL6',   // clave pública: solo puede llamar a cargar/guardar con un código exacto
  estado: 'idle',     // idle | guardando | ok | error
  hora: 0, t: null, oyentes: new Set(),
  get codigo() { return localStorage.getItem('ls-codigo') || ''; },
  set codigo(v) { v ? localStorage.setItem('ls-codigo', v) : localStorage.removeItem('ls-codigo'); },
  nuevoCodigo() {
    const A = '23456789ABCDEFGHJKMNPQRSTUVWXYZ', b = crypto.getRandomValues(new Uint8Array(10));
    return 'LETRA-' + [...b].map(x => A[x % A.length]).join('');
  },
  formato: c => c.replace(/^(LETRA-)(.{4})(.{4})(.*)$/, '$1$2-$3-$4'),
  limpiar: t => { const x = String(t).toUpperCase().replace(/[^A-Z0-9]/g, ''); return x.startsWith('LETRA') ? 'LETRA-' + x.slice(5) : ''; },
  async rpc(fn, args) {
    const r = await fetch(`${this.URL}/rest/v1/rpc/${fn}`, { method: 'POST', headers: { apikey: this.KEY, 'Content-Type': 'application/json' }, body: JSON.stringify(args) });
    if (!r.ok) throw new Error('HTTP ' + r.status);
    return r.status === 204 ? null : r.json();
  },
  avisar() { this.oyentes.forEach(f => f()); },
  programar() {
    if (!this.codigo) return;
    clearTimeout(this.t); this.estado = 'guardando'; this.avisar();
    this.t = setTimeout(() => this.subir(), 1500);
  },
  async subir() {
    if (!this.codigo) return;
    try { await this.rpc('guardar_partida', { p_codigo: this.codigo, p_caso: 'todos', p_progreso: leerTodo() }); this.estado = 'ok'; this.hora = Date.now(); }
    catch { this.estado = 'error'; }
    this.avisar();
  },
  async crear() { this.codigo = this.nuevoCodigo(); await this.subir(); if (this.estado === 'error') { this.codigo = ''; throw new Error('sin conexión'); } },
  async retomar(texto) {
    const cod = this.limpiar(texto);
    if (cod.length < 12) throw new Error('formato');
    const r = await this.rpc('cargar_partida', { p_codigo: cod });
    if (!r) throw new Error('no existe');
    localStorage.setItem(CLAVE, JSON.stringify(r.progreso || {})); this.codigo = cod; this.estado = 'ok'; this.hora = Date.now();
  },
  dejar() { clearTimeout(this.t); this.codigo = ''; this.estado = 'idle'; this.avisar(); }
};
addEventListener('online', () => { if (Nube.estado === 'error') Nube.subir(); });

/* ================= reglas del caso ================= */
let CASOS = [];
const getCaso = id => CASOS.find(c => c.caso.id === id).caso;
const kCand = (cap, cand) => cap.id + '/' + cand.id;

const capCompleto = (cap, p) => cap.candados.every(c => c.opcional || p.resueltos.includes(kCand(cap, c)));
function capsAbiertos(caso, p) {
  let n = 1;
  while (n < caso.capitulos.length && capCompleto(caso.capitulos[n - 1], p)) n++;
  return n;
}
const todoCompleto = (caso, p) => caso.capitulos.every(c => capCompleto(c, p));

function pistasDeCap(cap, p) {
  const ids = [...cap.pistas];
  for (const c of cap.candados) if (p.resueltos.includes(kCand(cap, c))) ids.push(...(c.revela?.pistas || []));
  return ids;
}
const secretosVisibles = (caso, p) => (caso.secretos || []).filter(s => p.secretos.includes(s.id));

// Foliado: cada pista tiene un número de foja fijo, según el orden del expediente.
const _folios = {};
function foja(caso, pid) {
  if (!_folios[caso.id]) {
    const lista = [];
    const sumar = id => { if (!lista.includes(id)) lista.push(id); };
    caso.capitulos.forEach(c => { c.pistas.forEach(sumar); c.candados.forEach(k => (k.revela?.pistas || []).forEach(sumar)); });
    (caso.secretos || []).forEach(s => (s.pistas || []).forEach(sumar));
    _folios[caso.id] = lista;
  }
  return _folios[caso.id].indexOf(pid) + 1;
}

// Cada material tiene su letra: acta a máquina, registro de sistema, nota a mano, rótulo de evidencia.
function estiloPista(p) {
  if (p.estilo) return p.estilo;
  if (p.tipo === 'descripcion') return 'rotulo';
  const t = p.titulo.toLowerCase();
  if (/registro|auditor|directorio|comprobante|ticket|tabla|pesaje|sistema|cámaras|plano|talles|botinero|alarma|internos|planilla|cartelera|entrada/.test(t)) return 'registro';
  if (/diario|nota|manuscrit|borrador|carta|marcador|agenda/.test(t)) return 'manuscrito';
  return 'maquina';
}

/* ================= sonido: todo sintetizado, sin archivos ================= */
const Sonido = {
  ctx: null, maestro: null, amb: null,
  activo: localStorage.getItem('fojas-sonido') !== 'no',

  iniciar() {
    if (this.ctx) { this.ctx.resume?.(); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    this.ctx = new AC();
    this.maestro = this.ctx.createGain();
    this.maestro.gain.value = this.activo ? 1 : 0;
    this.maestro.connect(this.ctx.destination);
    this.ambiente();
  },
  _ruido(seg = 2) {
    const n = this.ctx.sampleRate * seg, b = this.ctx.createBuffer(1, n, this.ctx.sampleRate), d = b.getChannelData(0);
    let ult = 0;
    for (let i = 0; i < n; i++) { const w = Math.random() * 2 - 1; ult = (ult + 0.12 * w) / 1.12; d[i] = ult * 3.2 + w * 0.15; }
    return b;
  },
  ambiente() {
    const c = this.ctx;
    this.amb = c.createGain(); this.amb.gain.value = 0.9; this.amb.connect(this.maestro);
    // lluvia: ruido filtrado con un vaivén lento
    const lluvia = c.createBufferSource(); lluvia.buffer = this._ruido(3); lluvia.loop = true;
    const hp = c.createBiquadFilter(); hp.type = 'highpass'; hp.frequency.value = 700;
    const lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 7000;
    const g = c.createGain(); g.gain.value = 0.05;
    const lfo = c.createOscillator(); lfo.frequency.value = 0.11;
    const lfoG = c.createGain(); lfoG.gain.value = 0.012; lfo.connect(lfoG).connect(g.gain);
    lluvia.connect(hp).connect(lp).connect(g).connect(this.amb);
    // zumbido de tubo fluorescente, muy bajo
    for (const [f, v] of [[100, 0.006], [200, 0.003]]) {
      const o = c.createOscillator(); o.type = 'sine'; o.frequency.value = f;
      const og = c.createGain(); og.gain.value = v; o.connect(og).connect(this.amb); o.start();
    }
    lluvia.start(); lfo.start();
  },
  duck(si) { if (this.amb) this.amb.gain.setTargetAtTime(si ? 0.3 : 0.9, this.ctx.currentTime, 0.35); },
  alternar() {
    this.activo = !this.activo;
    localStorage.setItem('fojas-sonido', this.activo ? 'si' : 'no');
    if (this.maestro) this.maestro.gain.setTargetAtTime(this.activo ? 1 : 0, this.ctx.currentTime, 0.1);
    return this.activo;
  },
  vibra(p) { try { navigator.vibrate && navigator.vibrate(p); } catch { /* sin vibración */ } },

  // golpecito de ruido filtrado
  _rafaga({ dur = 0.1, tipo = 'bandpass', f = 2500, q = 1, pico = 0.3 }) {
    if (!this.ctx || !this.activo) return;
    const c = this.ctx, t = c.currentTime;
    const s = c.createBufferSource(); s.buffer = this._ruido(0.5);
    const fl = c.createBiquadFilter(); fl.type = tipo; fl.frequency.value = f; fl.Q.value = q;
    const g = c.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(pico, t + 0.008); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    s.connect(fl).connect(g).connect(this.maestro); s.start(t); s.stop(t + dur + 0.05);
  },
  _tono({ f = 440, f2 = null, dur = 0.15, tipo = 'sine', pico = 0.3, lp = null, retraso = 0 }) {
    if (!this.ctx || !this.activo) return;
    const c = this.ctx, t = c.currentTime + retraso;
    const o = c.createOscillator(); o.type = tipo; o.frequency.setValueAtTime(f, t);
    if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + dur);
    const g = c.createGain(); g.gain.setValueAtTime(pico, t); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    let nodo = o;
    if (lp) { const fl = c.createBiquadFilter(); fl.type = 'lowpass'; fl.frequency.value = lp; nodo = o.connect(fl); }
    nodo.connect(g).connect(this.maestro); o.start(t); o.stop(t + dur + 0.05);
  },
  papel() { this._rafaga({ dur: 0.16, f: 3200, q: 0.6, pico: 0.22 }); },
  tecla() { this._rafaga({ dur: 0.035, tipo: 'highpass', f: 2600, pico: 0.28 }); this._tono({ f: 1300, dur: 0.02, pico: 0.05 }); },
  sello() { this._tono({ f: 120, f2: 42, dur: 0.3, pico: 0.9, lp: 400 }); this._rafaga({ dur: 0.1, tipo: 'lowpass', f: 900, pico: 0.5 }); },
  abrir() { this._tono({ f: 2100, dur: 0.05, tipo: 'triangle', pico: 0.2 }); this._tono({ f: 1300, dur: 0.09, tipo: 'triangle', pico: 0.2, retraso: 0.07 }); this._rafaga({ dur: 0.05, tipo: 'highpass', f: 3000, pico: 0.15, }); },
  error() { this._tono({ f: 95, dur: 0.25, tipo: 'sawtooth', pico: 0.22, lp: 380 }); },
  lampara() { this._rafaga({ dur: 0.35, tipo: 'bandpass', f: 120, q: 1.5, pico: 0.5 }); this._tono({ f: 120, dur: 0.4, pico: 0.07 }); },
};

/* ================= narración: mp3 si existe; si no, voz del navegador ================= */
const VOZ = typeof speechSynthesis !== 'undefined' && typeof SpeechSynthesisUtterance !== 'undefined' ? speechSynthesis : null;
const Narrador = {
  VOCES: {},
  audio: new Audio(),
  token: 0,
  pausado: false,

  async init() {
    try { this.VOCES = (await getJSON('voces.json')).voces; } catch { this.VOCES = {}; }
  },
  pausar() { this.pausado = true; this.audio.pause(); VOZ?.pause(); },
  reanudar() {
    this.pausado = false;
    if (this.audio.src && !this.audio.ended && this.audio.paused) this.audio.play().catch(() => {});
    VOZ?.resume();
  },
  parar() {
    this.pausado = false;
    this.token++;
    this.audio.pause();
    VOZ?.cancel();
    Sonido.duck(false);
  },
  async leer(caso, clave, lineas, alLinea, alFinal, desde = 0) {
    this.parar();
    const mio = this.token;
    Sonido.duck(true);
    for (let i = desde; i < lineas.length; i++) {
      if (mio !== this.token) return;
      alLinea(i);
      const voz = this.VOCES[caso.personajes[lineas[i].habla]?.voz] || {};
      const sono = await this.mp3(`audio/${caso.id}/${clave}-${i}.mp3`, mio);
      if (mio !== this.token) return;
      if (!sono) await this.hablar(lineas[i].texto, voz, mio);
    }
    if (mio === this.token) { Sonido.duck(false); alFinal(); }
  },
  mp3(url, mio) {
    return new Promise(resolve => {
      const a = this.audio;
      let listo = false;
      const fin = ok => { if (listo) return; listo = true; clearInterval(vigilar); a.onended = a.onerror = null; resolve(ok); };
      const vigilar = setInterval(() => { if (mio !== this.token) fin(true); }, 200);
      a.onended = () => fin(true);
      a.onerror = () => fin(false);
      a.src = url;
      a.play().catch(() => fin(false));
    });
  },
  hablar(texto, voz, mio) {
    return new Promise(resolve => {
      let listo = false, t;
      const fin = () => { if (!listo) { listo = true; clearTimeout(t); resolve(); } };
      if (!VOZ) { t = setTimeout(fin, Math.max(2500, texto.length * 60)); return; }   // sin voz en este navegador: la escena sigue con el tiempo de lectura
      const u = new SpeechSynthesisUtterance(texto);
      const lang = (voz.voz || 'es-AR').split('-').slice(0, 2).join('-');
      u.lang = lang;
      const vs = VOZ.getVoices();
      const v = vs.find(x => x.lang.replace('_', '-') === lang) || vs.find(x => x.lang.startsWith('es'));
      if (v) u.voice = v;
      u.rate = 1 + (parseInt(voz.rate) || 0) / 100;
      u.pitch = Math.min(2, Math.max(0.5, 1 + (parseInt(voz.pitch) || 0) / 20));
      u.onend = u.onerror = fin;
      // si el dispositivo no tiene voz o no avisa cuándo termina, la escena sigue sola con el tiempo de lectura
      t = setTimeout(fin, vs.length ? texto.length * 110 + 4000 : Math.max(2500, texto.length * 60));
      VOZ.speak(u);
    });
  }
};

/* ================= ajustes: efectos de luz (se pueden apagar) ================= */
const AJUSTES = { luz: localStorage.getItem('ls-luz') !== 'no' };
const aplicarLuz = () => document.body.classList.toggle('sin-luz', !AJUSTES.luz);

/* ================= luz de escritorio: la lámpara sigue el dedo ================= */
const Luz = {
  init() {
    const haz = h('div', { class: 'luz-haz' });
    document.body.append(h('div', { class: 'vineta', 'aria-hidden': 'true' }), h('div', { class: 'luz', 'aria-hidden': 'true' }, haz));
    aplicarLuz();
    let tx = 50, ty = 14, x = 50, y = 14, lado = 0;
    // el gradiente no cambia nunca: solo se desplaza la capa (transform), sin repintar la pantalla
    const colocar = () => { haz.style.transform = `translate3d(${(x / 100 * innerWidth - lado / 2).toFixed(1)}px, ${(y / 100 * innerHeight - lado / 2).toFixed(1)}px, 0)`; };
    const medir = () => { lado = haz.offsetWidth; colocar(); };
    medir();
    addEventListener('resize', medir);
    const mover = (cx, cy) => { tx = cx / innerWidth * 100; ty = Math.min(70, cy / innerHeight * 100); };
    addEventListener('pointermove', e => mover(e.clientX, e.clientY), { passive: true });
    addEventListener('touchmove', e => mover(e.touches[0].clientX, e.touches[0].clientY), { passive: true });
    addEventListener('touchstart', e => mover(e.touches[0].clientX, e.touches[0].clientY), { passive: true });
    const bucle = () => {
      if (!document.hidden && AJUSTES.luz && !reducirMovimiento && (Math.abs(tx - x) > 0.05 || Math.abs(ty - y) > 0.05)) {
        x += (tx - x) * 0.08; y += (ty - y) * 0.08;
        colocar();
      }
      requestAnimationFrame(bucle);
    };
    bucle();
  }
};

/* ================= piezas de interfaz ================= */
let tickFns = [], limpiezas = [];
let cerraduras = [], ultimaCerr = null, cerrarEscena = null, anclajes = null;
const fojasAbiertas = new Set();     // «caso:pista»: lo que el grupo dejó abierto, aunque la pantalla se rehaga
const ultimoCuerpo = {};              // caso -> índice del cuerpo en el que estaban
let enCuerpo = false;
setInterval(() => tickFns.forEach(f => f()), 1000);
let nuevas = new Set();      // pistas recién reveladas
let selladas = new Set();    // candados recién resueltos (el sello cae con golpe)

function nuevaVista() {
  Narrador.parar(); tickFns = [];
  limpiezas.forEach(f => f()); limpiezas = [];
  cerraduras = []; ultimaCerr = null; anclajes = null; enCuerpo = false;
  cerrarEscena?.();
  document.querySelectorAll('.titulo-cuerpo').forEach(n => n.remove());
  document.body.classList.remove('bloqueado');
}
function montar(nodos, mantener = false) {
  const y = window.scrollY;
  $app.replaceChildren(...[nodos].flat(Infinity).filter(Boolean));
  window.scrollTo(0, mantener ? y : 0);
}

// Sello de goma. El giro es siempre el mismo para el mismo texto.
function sello(texto, color = 'violeta', extra = '') {
  const giro = ((hash(texto) % 70) / 10 - 3.5).toFixed(1);
  return h('span', { class: `sello ${color} ${extra}`.trim(), style: `--giro:${giro}deg` }, texto);
}

function botonSonido() {
  const b = h('button', { class: 'btn-sonido', 'aria-label': 'Sonido', 'aria-pressed': String(Sonido.activo) }, icono(Sonido.activo ? 'sonido' : 'silencio'));
  b.onclick = () => { Sonido.iniciar(); const on = Sonido.alternar(); b.setAttribute('aria-pressed', String(on)); b.replaceChildren(icono(on ? 'sonido' : 'silencio')); };
  return b;
}
function botonLuz() {
  const b = h('button', { class: 'btn-sonido', 'aria-label': 'Efectos de luz', 'aria-pressed': String(AJUSTES.luz) }, icono(AJUSTES.luz ? 'luz' : 'luzoff'));
  b.onclick = () => {
    AJUSTES.luz = !AJUSTES.luz; localStorage.setItem('ls-luz', AJUSTES.luz ? 'si' : 'no'); aplicarLuz();
    b.setAttribute('aria-pressed', String(AJUSTES.luz)); b.replaceChildren(icono(AJUSTES.luz ? 'luz' : 'luzoff'));
  };
  return b;
}
const ajustes = () => h('div', { class: 'ajustes' }, botonLuz(), botonSonido());
const barra = (izq, accion, derecha) => h('div', { class: 'barra' },
  h('button', { class: 'volver', onclick: accion }, izq),
  h('span', { class: 'titulo-barra' }, derecha || ''),
  ajustes());

function dock(id, activa) {
  const items = [['cuerpos', 'Caso', () => (enCuerpo || ultimoCuerpo[id] == null ? vistaCaso(id) : vistaCapitulo(id, ultimoCuerpo[id]))], ['archivo', 'Archivo', () => vistaArchivo(id)],
    ['personas', 'Sospechosos', () => vistaFichas(id)], ['cuaderno', 'Cuaderno', () => vistaNotas(id)], ['llave', 'Clave', () => vistaClave(id)]];
  return h('nav', { class: 'dock', 'aria-label': 'Herramientas del caso' }, items.map(([ic, txt, fn]) =>
    h('button', { class: 'dock-item' + (activa === ic ? ' activo' : ''), 'aria-current': activa === ic ? 'page' : null, onclick: () => { Sonido.papel(); fn(); } }, icono(ic), h('span', {}, txt))));
}

// Fojas ancladas: las que el grupo quiere tener a la vista junto a la cerradura o la clave (hasta 4).
function alternarAncla(caso, pid) {
  const a = progreso(caso.id).ancladas || [];
  guardar(caso.id, { ancladas: a.includes(pid) ? a.filter(x => x !== pid) : [...a, pid].slice(-4) });
  anclajes?.refrescar?.();
  document.querySelectorAll('.pin-ancla').forEach(b => b.pintar?.());
}
// En la barra de ancladas cada foja es una ficha de una línea; tocarla despliega la foja completa (de a una).
function panelAncladas(caso, nivel = 'h3') {
  const cont = h('section', { class: 'ancladas', 'aria-label': 'Fojas ancladas' });
  let abierta = null, foco = null;
  const pintar = () => {
    const lista = (progreso(caso.id).ancladas || []).filter(pid => caso.pistas[pid]);
    if (abierta && !lista.includes(abierta)) abierta = null;
    cont.hidden = !lista.length;
    const pista = abierta ? caso.pistas[abierta] : null;
    cont.replaceChildren(...(lista.length ? [h(nivel, { class: 'ancladas-t' }, 'Fojas ancladas'),
      h('div', { class: 'ancladas-fichas' }, lista.map(pid => {
        const sel = pid === abierta;
        return h('button', { class: 'ficha' + (sel ? ' sel' : ''), 'data-pid': pid, 'aria-expanded': String(sel), onclick: () => { abierta = sel ? null : pid; foco = pid; pintar(); } },
          h('b', {}, 'Fs. ' + foja(caso, pid)), h('span', {}, caso.pistas[pid].titulo));
      })),
      pista ? h('article', { class: `ancla est-${estiloPista(pista)}` },
        h('div', { class: 'ancla-cab' }, h('strong', {}, pista.titulo), h('span', { class: 'foja-num' }, 'Fs. ' + foja(caso, abierta))),
        h('div', { class: 'ancla-cuerpo' }, pista.contenido.map(l => h('p', { class: 'linea-doc' }, l))),
        h('div', { class: 'ancla-acciones' },
          h('button', { class: 'texto', onclick: () => { foco = abierta; abierta = null; pintar(); } }, 'Cerrar'),
          h('button', { class: 'texto', onclick: () => alternarAncla(caso, abierta) }, 'Quitar de las ancladas'))) : null].filter(Boolean) : []));
    if (foco) { cont.querySelector(`.ficha[data-pid="${foco}"]`)?.focus({ preventScroll: true }); foco = null; }
  };
  if (anclajes) anclajes.refrescar = pintar;
  pintar();
  return cont;
}

function cerrarConsejos() {
  localStorage.setItem('ls-consejo-ancla', '1');
  document.querySelectorAll('.consejo').forEach(n => n.remove());
}
function consejoAncla() {
  return h('p', { class: 'consejo' }, h('span', {}, 'Consejo: toquen la chincheta de una foja y queda a la vista junto a las cerraduras.'),
    h('button', { class: 'texto', onclick: cerrarConsejos }, 'Entendido'));
}
function pinAncla(caso, pid) {
  const b = h('button', { class: 'pin-ancla' }, icono('pin'));
  b.pintar = () => {
    const on = (progreso(caso.id).ancladas || []).includes(pid);
    b.setAttribute('aria-pressed', String(on)); b.classList.toggle('puesta', on);
    b.setAttribute('aria-label', (on ? 'Quitar de las ancladas la foja ' : 'Anclar junto a los candados la foja ') + foja(caso, pid));
  };
  b.onclick = () => { alternarAncla(caso, pid); cerrarConsejos(); Sonido.papel(); };
  b.pintar();
  return b;
}
const hayNuevas = () => {
  const n = document.querySelectorAll('.foja-hoja[data-nueva]').length, b = document.querySelector('.contador-nuevas');
  if (b) { b.hidden = !n; b.textContent = n === 1 ? '1 foja nueva sin leer' : `${n} fojas nuevas sin leer`; }
};

// Una foja: papel inclinado sobre la pila que se levanta y se endereza al tocarlo.
function hoja(caso, pid, revelada = false) {
  const pista = caso.pistas[pid];
  const est = estiloPista(pista);
  const recien = nuevas.has(pid);
  const sinVer = recien || (revelada && !(progreso(caso.id).vistas || []).includes(pid));   // se queda marcada hasta que la abran o la toquen
  const esNueva = sinVer;
  const esAbierta = recien || fojasAbiertas.has(caso.id + ':' + pid);
  const inc = (((hash(pid) % 21) - 10) / 10 * 0.9).toFixed(2);
  const art = h('article', { class: `foja-hoja est-${est}` + (esAbierta ? ' abierta' : ''), id: 'foja-' + pid, style: `--inc:${inc}deg`, 'data-nueva': esNueva ? '1' : null });
  const interior = h('div', { class: 'foja-interior', id: 'fi-' + pid, inert: esAbierta ? null : '' },
    pista.contenido.map(l => h('p', { class: 'linea-doc' }, l)),
    anclajes && !localStorage.getItem('ls-consejo-ancla') ? consejoAncla() : null,
    pista.imprimible ? h('button', { class: 'texto', onclick: () => imprimir(caso, [pid]) }, 'Imprimir esta foja') : null);
  const cab = h('button', { class: 'foja-cab', 'aria-expanded': String(esAbierta), 'aria-controls': 'fi-' + pid },
    h('span', { class: 'foja-titulo' }, pista.titulo),
    h('span', { class: 'foja-num' }, 'Fs. ' + foja(caso, pid)),
    h('span', { class: 'foja-previa' }, pista.contenido[0]));
  cab.onclick = () => {
    if (art.hasAttribute('data-nueva')) {
      guardar(caso.id, { vistas: [...new Set([...(progreso(caso.id).vistas || []), pid])] });
      art.removeAttribute('data-nueva'); art.querySelector('.sello.esquina')?.remove(); hayNuevas();
    }
    const ab = art.classList.toggle('abierta');
    cab.setAttribute('aria-expanded', String(ab));
    if (ab) { fojasAbiertas.add(caso.id + ':' + pid); interior.removeAttribute('inert'); Sonido.papel(); } else { fojasAbiertas.delete(caso.id + ':' + pid); interior.setAttribute('inert', ''); }
  };
  if (esNueva) art.append(sello('Nueva', 'rojo', 'esquina'));
  art.append(cab, anclajes ? pinAncla(caso, pid) : null, h('div', { class: 'foja-cuerpo' }, interior));
  return art;
}

// Transcripción de una escena (plegada: se puede leer o escuchar); el botón abre el modo escena.
function acta(caso, clave, lineas, textoBoton, titulo) {
  const filas = lineas.map(L => {
    const narra = L.habla === 'narrador';
    return h('div', { class: 'fila-acta ' + (narra ? 'narra' : '') },
      h('span', { class: 'quien' }, narra ? '' : (caso.personajes[L.habla]?.nombre || L.habla)),
      h('span', { class: 'dice' }, L.texto));
  });
  const play = h('button', { class: 'play', onclick: () => abrirEscena(caso, clave, lineas, titulo || caso.titulo) },
    h('span', { class: 'triangulo', 'aria-hidden': 'true' }), textoBoton);
  return h('div', { class: 'acta' }, h('div', { class: 'mando' }, play),
    h('details', { class: 'transcripcion' }, h('summary', {}, 'Leer la escena'), filas));
}

// Modo escena: una línea por vez, grande, como un radioteatro. Atrapa el foco, se cierra con Esc.
function abrirEscena(caso, clave, lineas, titulo) {
  Sonido.iniciar(); Sonido.papel();
  const origen = document.activeElement, origenTxt = origen?.textContent;
  document.body.classList.add('bloqueado');
  $app.setAttribute('inert', '');
  let idx = 0, manual = false;
  const centro = h('div', { class: 'escena-centro', 'aria-live': 'polite' });
  const puntos = h('div', { class: 'escena-puntos', 'aria-hidden': 'true' }, lineas.map(() => h('i')));
  const btnAnt = h('button', { class: 'secundario claro', onclick: () => { manual = true; arrancar(Math.max(0, idx - 1)); } }, 'Anterior');
  const btnSig = h('button', { class: 'principal claro', onclick: () => { if (idx + 1 < lineas.length) { manual = true; arrancar(idx + 1); } else fin(); } }, 'Siguiente');
  const btnPausa = h('button', { class: 'secundario claro', 'aria-pressed': 'false', onclick: () => alternarPausa() }, 'Pausa');
  const alternarPausa = () => {
    if (Narrador.pausado) { Narrador.reanudar(); btnPausa.textContent = 'Pausa'; btnPausa.setAttribute('aria-pressed', 'false'); }
    else { Narrador.pausar(); btnPausa.textContent = 'Reanudar'; btnPausa.setAttribute('aria-pressed', 'true'); }
  };
  const cerrar = desdeAtras => {
    Narrador.parar(); document.removeEventListener('keydown', teclas); removeEventListener('popstate', alAtras); ov.remove();
    if (desdeAtras !== true && history.state?.escena) history.back();
    document.body.classList.remove('bloqueado'); $app.removeAttribute('inert'); cerrarEscena = null;
    (origen?.isConnected ? origen : [...document.querySelectorAll('#app button')].find(b => b.textContent === origenTxt))?.focus?.();
  };
  const teclas = e => {
    if (e.key === 'Escape') { cerrar(); return; }
    if (e.key === 'ArrowRight') btnSig.click(); else if (e.key === 'ArrowLeft') btnAnt.click();
    if (e.key === 'Tab') {
      const fs = [...ov.querySelectorAll('button:not([disabled])')], a = fs[0], z = fs[fs.length - 1];
      if (e.shiftKey && document.activeElement === a) { z.focus(); e.preventDefault(); }
      else if (!e.shiftKey && document.activeElement === z) { a.focus(); e.preventDefault(); }
    }
  };
  const mostrar = i => {
    idx = i; btnAnt.disabled = i === 0;
    const L = lineas[i], narra = L.habla === 'narrador', nombre = caso.personajes[L.habla]?.nombre || L.habla;
    centro.replaceChildren(...[
      narra ? h('div', { class: 'escena-narra', 'aria-hidden': 'true' }, 'Voz en off')
        : h('div', { class: 'monograma', 'aria-hidden': 'true' }, iniciales(nombre)),
      narra ? null : h('div', { class: 'escena-quien' }, nombre),
      h('p', { class: 'escena-texto' + (narra ? ' narra' : '') }, L.texto)].filter(Boolean));
    centro.classList.toggle('sin-anim', manual); manual = false;   // al tocar «Siguiente»/«Anterior» la línea aparece al instante
    [...puntos.children].forEach((p, k) => p.className = k < i ? 'hecho' : k === i ? 'ahora' : '');
  };
  const fin = () => {
    Narrador.parar();
    centro.replaceChildren(h('p', { class: 'escena-texto narra' }, 'Fin de la escena.'),
      h('div', { class: 'fila centrada' },
        h('button', { class: 'secundario claro', onclick: () => arrancar(0) }, 'Volver a escuchar'),
        h('button', { class: 'principal claro', onclick: () => cerrar() }, 'Cerrar')));
    [...puntos.children].forEach(p => p.className = 'hecho');
    btnSig.disabled = true; btnPausa.disabled = true; Sonido.papel();
    centro.querySelector('.principal')?.focus();
  };
  const arrancar = desde => { btnSig.disabled = false; btnPausa.disabled = false; btnPausa.textContent = 'Pausa'; btnPausa.setAttribute('aria-pressed', 'false'); Narrador.leer(caso, clave, lineas, mostrar, fin, desde); };
  const ov = h('div', { class: 'escena', role: 'dialog', 'aria-modal': 'true', 'aria-label': titulo },
    h('div', { class: 'escena-cab' }, h('span', {}, titulo), h('button', { class: 'cerrar', 'aria-label': 'Cerrar escena', onclick: () => cerrar() }, icono('cerrar'))),
    centro, puntos, h('div', { class: 'escena-pie' }, btnAnt, btnPausa, btnSig));
  cerrarEscena = cerrar;
  const alAtras = () => cerrar(true);   // el botón «atrás» del sistema cierra la escena, no sale del caso
  history.pushState({ escena: 1 }, '');
  addEventListener('popstate', alAtras);
  document.addEventListener('keydown', teclas);
  document.body.append(ov);
  btnSig.focus();
  arrancar(0);
}

// Instrucciones: son una secuencia real, por eso van numeradas. Plegadas después de la primera vez.
function instrucciones(alEntender, abierta = true) {
  const det = h('details', { class: 'hoja instrucciones' },
    h('summary', {}, 'Cómo se juega'),
    h('ol', {}, [
      'Escuchen la escena y lean las fojas. Toquen una foja para levantarla.',
      'Crucen los datos: cada candado se resuelve con lo que dicen las pruebas.',
      'Escriban el código en la cerradura. Si abre, se suma material nuevo y se destraba el siguiente cuerpo.',
      'Un teléfono, un año o una contraseña suelta se prueba en la pestaña Clave.'].map(t => h('li', {}, t))),
    alEntender ? h('button', { class: 'principal', onclick: () => alEntender(det) }, 'Entendido') : null);
  det.open = abierta;
  return det;
}
function vistaInstrucciones() {
  nuevaVista();
  montar([h('div', { class: 'barra' }, h('button', { class: 'volver', onclick: vistaInicio }, 'Casos'), h('span'), ajustes()),
    h('h1', { class: 'titulo-vista' }, 'Cómo se juega'), instrucciones(null, true),
    h('button', { class: 'principal ancho', onclick: vistaInicio }, 'Volver al archivo')]);
}

/* ================= vistas ================= */
const LETRA_CHICA = 'LA COMISARÍA NO SE RESPONSABILIZA POR CONCLUSIONES APRESURADAS. TODA PRUEBA DEBE LEERSE COMPLETA ANTES DE ACUSAR. LAS COARTADAS SE VERIFICAN, NO SE CREEN. EL SOSPECHOSO PUEDE GUARDAR SILENCIO; LA EVIDENCIA, NO. LA PRESENTE ACTA CARECE DE VALOR SI FALTA ALGUNA FOJA. ';
function ventana(alto = '', anima = false) {
  return h('div', { class: 'ventana ' + alto + (anima ? ' anima' : '') },
    h('p', { class: 'letra-chica', 'aria-hidden': 'true' }, LETRA_CHICA.repeat(16)),
    h('div', { class: 'letrero', role: 'img', 'aria-label': NOMBRE },
      h('div', { class: 'censura negra', 'aria-hidden': 'true' }, h('span', {}, h('b', {}, 'Letra'))),
      h('div', { class: 'censura roja', 'aria-hidden': 'true' }, h('span', {}, 'Chica')),
      h('small', { 'aria-hidden': 'true' }, 'Casos policiales')));
}

function vistaEntrada() {
  nuevaVista();
  document.body.classList.add('apagada');
  const marca = h('input', { type: 'checkbox', id: 'con-sonido' });
  marca.checked = Sonido.activo;
  const marcaLuz = h('input', { type: 'checkbox', id: 'con-luz' });
  marcaLuz.checked = AJUSTES.luz;
  montar(h('main', { class: 'entrada' },
    h('h1', { class: 'solo-lectores' }, NOMBRE),
    ventana('alta', true),
    h('p', { class: 'lema' }, 'Un expediente, un celular y toda la mesa pensando. Mejor con la luz baja y el volumen medio.'),
    h('button', { class: 'principal grande', onclick: () => {
      Sonido.activo = marca.checked; localStorage.setItem('fojas-sonido', Sonido.activo ? 'si' : 'no');
      AJUSTES.luz = marcaLuz.checked; localStorage.setItem('ls-luz', AJUSTES.luz ? 'si' : 'no'); aplicarLuz();
      Sonido.iniciar(); Sonido.lampara(); Sonido.vibra(20);
      document.body.classList.remove('apagada'); document.body.classList.add('encendida');
      vistaInicio();
    } }, 'Entrar'),
    h('label', { class: 'opt-sonido' }, marca, h('span', {}, 'Con sonido ambiente')),
    h('label', { class: 'opt-sonido' }, marcaLuz, h('span', {}, 'Con efectos de luz (lámpara, viñeta y grano)'))));
}

function panelNube() {
  const cuerpo = h('div', {}), msg = h('div', { 'aria-live': 'polite' });
  const hace = () => { const m = Math.round((Date.now() - Nube.hora) / 60000); return m < 1 ? 'recién' : `hace ${m} min`; };
  const pintar = () => {
    if (!cuerpo.isConnected && cuerpo.dataset.listo) { Nube.oyentes.delete(pintar); return; }
    cuerpo.dataset.listo = '1';
    if (Nube.codigo) {
      const est = { guardando: 'Guardando…', ok: 'Guardada ' + hace() + '.', error: 'Sin conexión: se guarda en este celular y se sube cuando vuelva.', idle: 'Se guarda sola cada vez que avanzan.' }[Nube.estado];
      cuerpo.replaceChildren(
        h('h3', {}, 'Partida guardada en la nube'),
        h('p', {}, 'Con este código siguen desde otro celular. Quien lo tenga puede ver y cambiar la partida: compártanlo solo con el grupo.'),
        h('p', { class: 'codigo-partida', 'aria-label': 'Código de partida' }, Nube.formato(Nube.codigo)),
        h('p', { class: 'progreso' }, est),
        h('div', { class: 'fila' },
          h('button', { class: 'secundario', onclick: async () => { try { await navigator.clipboard.writeText(Nube.codigo); msg.replaceChildren(h('p', { class: 'aviso bien' }, 'Código copiado.')); } catch { msg.replaceChildren(h('p', { class: 'aviso mal' }, 'No se pudo copiar: anótenlo.')); } } }, 'Copiar código'),
          h('button', { class: 'texto', onclick: () => { Nube.dejar(); msg.replaceChildren(); } }, 'Dejar de guardar en la nube')));
    } else {
      const campo = h('input', { class: 'campo-escrito', type: 'text', placeholder: 'LETRA-XXXX-XXXX-XX', autocapitalize: 'characters', autocomplete: 'off', spellcheck: 'false', 'aria-label': 'Código de partida' });
      cuerpo.replaceChildren(
        h('h3', {}, 'Guardar la partida'),
        h('p', {}, 'Sin cuenta ni contraseña: reciben un código para retomar el caso desde otro celular. Si no lo usan, todo sigue guardado en este.'),
        h('div', { class: 'fila' }, h('button', { class: 'principal', onclick: async e => {
          e.target.disabled = true; msg.replaceChildren();
          try { await Nube.crear(); Sonido.papel(); } catch { msg.replaceChildren(h('p', { class: 'aviso mal' }, 'No hay conexión ahora. Prueben de nuevo cuando vuelva.')); }
          e.target.disabled = false; pintar(); } }, 'Guardar en la nube')),
        h('p', { class: 'progreso' }, 'O retomen una partida con su código (reemplaza el avance de este celular):'),
        h('div', { class: 'panel-escrito' }, campo, h('button', { class: 'secundario', onclick: async e => {
          e.target.disabled = true; msg.replaceChildren();
          try { await Nube.retomar(campo.value); Sonido.papel(); vistaInicio(); return; }
          catch (er) { msg.replaceChildren(h('p', { class: 'aviso mal' }, er.message === 'no existe' ? 'No existe ninguna partida con ese código.' : er.message === 'formato' ? 'El código está incompleto. Empieza con LETRA-.' : 'No hay conexión ahora.')); }
          e.target.disabled = false; } }, 'Retomar')));
    }
  };
  Nube.oyentes.add(pintar); pintar();
  return h('div', { class: 'hoja nube' }, cuerpo, msg);
}

function vistaInicio() {
  nuevaVista();
  montar([
    h('div', { class: 'barra' }, h('span'), h('span'), ajustes()),
    h('h1', { class: 'solo-lectores' }, NOMBRE),
    ventana(),
    h('p', { class: 'lema chico' }, 'Elijan un expediente. Lean, crucen los datos y prueben los códigos hasta dar con el culpable.'),
    CASOS.map(({ caso }, i) => {
      const p = progreso(caso.id);
      const hechos = caso.capitulos.reduce((n, c) => n + c.candados.filter(k => p.resueltos.includes(kCand(c, k))).length, 0);
      const total = caso.capitulos.reduce((n, c) => n + c.candados.length, 0);
      return h('button', { class: 'carpeta', 'data-tipo': caso.tipo, style: `--giro:${i % 2 ? .6 : -.5}deg`, onclick: () => { Sonido.papel(); vistaCaso(caso.id); } },
        h('span', { class: 'pestana' }, 'Expte. ' + nroExpte(caso)),
        h('span', { class: 'carpeta-cuerpo' },
          h('span', { class: 'carpeta-titulo' }, caso.titulo),
          h('span', { class: 'carpeta-datos' }, `${caso.tipo === 'robo' ? 'Robo' : 'Asesinato'}, unos ${caso.duracion_min} minutos, grado ${caso.dificultad} de 3`),
          hechos > 0 && !p.resuelto ? h('span', { class: 'carpeta-datos avance' }, `En curso: ${hechos} de ${total} candados`) : null),
        p.resuelto ? sello('Resuelto', 'violeta', 'chico') : null);
    }),
    panelNube(),
    h('button', { class: 'texto reinicio', onclick: vistaInstrucciones }, 'Cómo se juega')
  ]);
}

function vistaCaso(id) {
  nuevaVista();
  const caso = getCaso(id), p = progreso(id);
  const abiertos = capsAbiertos(caso, p);
  const total = caso.capitulos.reduce((n, c) => n + c.candados.filter(k => !k.opcional).length, 0);
  const hechos = caso.capitulos.reduce((n, c) => n + c.candados.filter(k => !k.opcional && p.resueltos.includes(kCand(c, k))).length, 0);

  const zonaReinicio = h('div', { class: 'zona-reinicio' });
  const botonReinicio = h('button', { class: 'texto reinicio', onclick: () => pedirReinicio() }, 'Reiniciar este caso');
  const pedirReinicio = () => {
    zonaReinicio.replaceChildren(h('div', { class: 'hoja confirmar', role: 'alertdialog', 'aria-labelledby': 't-reinicio' },
      h('h3', { id: 't-reinicio' }, '¿Reiniciar el caso?'),
      h('p', {}, 'Se borra el progreso de este caso: candados resueltos, claves, fojas ancladas y notas. No se puede deshacer.'),
      h('div', { class: 'fila' },
        h('button', { class: 'principal', onclick: () => { zonaReinicio.replaceChildren(botonReinicio); botonReinicio.focus(); } }, 'Cancelar'),
        h('button', { class: 'secundario peligro', onclick: () => { reiniciar(id); vistaCaso(id); } }, 'Borrar progreso'))));
    const cancelar = () => { zonaReinicio.replaceChildren(botonReinicio); botonReinicio.focus(); };
    zonaReinicio.firstChild.addEventListener('keydown', e => {
      if (e.key === 'Escape') { e.preventDefault(); cancelar(); }
      if (e.key === 'Tab') { const bs = [...zonaReinicio.querySelectorAll('button')], i = bs.indexOf(document.activeElement); e.preventDefault(); bs[(i + (e.shiftKey ? -1 : 1) + bs.length) % bs.length].focus(); }
    });
    zonaReinicio.querySelector('.principal').focus();
    zonaReinicio.scrollIntoView({ block: 'center', behavior: reducirMovimiento ? 'auto' : 'smooth' });
  };
  zonaReinicio.append(botonReinicio);

  montar([
    barra('Casos', vistaInicio, 'Expte. ' + nroExpte(caso)),
    h('section', { class: 'hoja caratula' },
      h('p', { class: 'caratula-nro' }, 'Expediente ' + nroExpte(caso)),
      h('h1', {}, caso.titulo),
      acta(caso, 'intro', caso.intro, 'Escuchar la introducción', caso.titulo)),
    instrucciones(det => { localStorage.setItem('fojas-instr', '1'); det.open = false; }, !localStorage.getItem('fojas-instr')),
    h('h2', {}, 'Cuerpos del expediente'),
    h('p', { class: 'progreso' }, `${hechos} de ${total} candados resueltos.`),
    h('ol', { class: 'indice' }, caso.capitulos.slice(0, Math.min(caso.capitulos.length, abiertos + 1)).map((cap, i) => {
      const abierto = i < abiertos, hecho = capCompleto(cap, p);
      return h('li', {}, h('button', { class: 'cuerpo' + (hecho ? ' hecho' : '') + (abierto ? '' : ' cerrado'), disabled: !abierto, onclick: () => { Sonido.papel(); vistaCapitulo(id, i); } },
        h('span', { class: 'romano' }, romano(i + 1)),
        h('span', { class: 'cuerpo-titulo' }, cap.titulo, abierto ? null : h('small', {}, 'Se abre al resolver el cuerpo anterior')),
        hecho ? sello('Resuelto', 'violeta', 'chico') : null));
    }), caso.capitulos.length > abiertos + 1 ? h('li', { class: 'mas-cuerpos' }, `Y ${caso.capitulos.length - abiertos - 1} cuerpos más. Se abren de a uno, al resolver el anterior.`) : null),
    todoCompleto(caso, p)
      ? h('button', { class: 'principal ancho', onclick: () => vistaAcusacion(id) }, p.resuelto ? 'Ver la resolución' : 'Presentar la acusación')
      : null,
    zonaReinicio,
    dock(id, 'cuerpos')
  ]);
}

/* ---------- cuerpo (capítulo) ---------- */
function bloqueoRestante(p, key) {
  const b = p.bloqueos[key];
  return b && b.hasta > Date.now() ? b.hasta - Date.now() : 0;
}

// El teclado físico va a UNA sola cerradura: la que tocaste o, si no, la primera sin resolver.
function teclasFisicas(e) {
  if (e.target.closest?.('input, textarea, [contenteditable]') || e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.key === 'Enter' && e.target.closest?.('button')) return;
  const libre = c => !c.hecha && !c.trabada();
  const c = ultimaCerr && libre(ultimaCerr) ? ultimaCerr : cerraduras.find(libre);
  if (!c) return;
  if (/^\d$/.test(e.key)) { c.digito(e.key); e.preventDefault(); }
  else if (e.key === 'Backspace') { c.borrar(); e.preventDefault(); }
  else if (e.key === 'Enter') { c.intentar(); e.preventDefault(); }
}

// Cerradura de combinación: teclado con visor para códigos numéricos; renglón a mano para respuestas escritas.
function planilla(caso, cap, cand, alResolver) {
  const key = kCand(cap, cand);
  const MAX = 4;   // intentos antes de una pausa
  if (progreso(caso.id).resueltos.includes(key)) {
    const cae = selladas.has(key);
    const nuevas_ = cand.revela?.pistas || [];
    const el = h('section', { class: 'hoja planilla resuelta', id: 'cand-' + cap.id + '-' + cand.id }, h('p', {}, cand.pregunta),
      h('div', { class: 'visor apagado', 'aria-label': 'Código aceptado: ' + cand.codigo }, h('span', { class: 'led', 'aria-hidden': 'true' }), h('span', { class: 'digitos' }, String(cand.codigo).toUpperCase())),
      nuevas_.length ? h('button', { class: 'texto', onclick: () => document.getElementById('foja-' + nuevas_[0])?.scrollIntoView({ block: 'center', behavior: reducirMovimiento ? 'auto' : 'smooth' }) },
        `Se sumó material: ver Fs. ${foja(caso, nuevas_[0])}${nuevas_.length > 1 ? ` y ${nuevas_.length - 1} más` : ''}`) : null,
      sello('Resuelto', 'violeta', cae ? 'cae' : ''));
    if (cae) { setTimeout(() => { Sonido.sello(); Sonido.vibra(35); }, reducirMovimiento ? 0 : 180); }
    return el;
  }

  const msg = h('div', { 'aria-live': 'polite' });
  const numerico = cand.tipo === 'numero';
  let valor = '', visor, estabaBloq = null, mostradas = -1;
  const estado = () => progreso(caso.id).bloqueos[key] || { fallos: 0, pausas: 0, hasta: 0 };
  const trabada = () => bloqueoRestante(progreso(caso.id), key) > 0;
  const pips = h('div', { class: 'intentos' }, Array.from({ length: MAX }, () => h('i')));
  const textoBloq = h('span');
  const historial = h('p', { class: 'probados' });
  const bloqueoSello = h('div', {});
  const ayudasBox = h('div', {});
  const btnAyuda = h('button', { class: 'secundario' });
  let panel;

  function pintar() { if (visor) { visor.querySelector('.digitos').textContent = valor; visor.classList.toggle('vacio', !valor); } }
  function intentar() {
    if (trabada() || !valor.trim()) return;
    const p = progreso(caso.id);
    if (normalizar(valor) === normalizar(cand.codigo)) {
      ctl.hecha = true;
      Sonido.abrir(); Sonido.vibra(20);
      guardar(caso.id, { resueltos: [...p.resueltos, key], bloqueos: { ...p.bloqueos, [key]: { fallos: 0, pausas: 0, hasta: 0 } } });
      (cand.revela?.pistas || []).forEach(x => nuevas.add(x));
      selladas.add(key);
      panel.classList.add('abre');
      setTimeout(alResolver, reducirMovimiento ? 0 : 240);
      return;
    }
    Sonido.error(); Sonido.vibra([50, 40, 50]);
    const probado = numerico ? valor : valor.trim();
    const prev = estado();
    let fallos = (prev.fallos || 0) + 1, pausas = prev.pausas || 0, hasta = 0;
    if (fallos >= MAX) { pausas += 1; hasta = Date.now() + Math.min(60, 15 * 2 ** (pausas - 1)) * 1000; fallos = MAX - 1; }
    guardar(caso.id, { bloqueos: { ...p.bloqueos, [key]: { fallos, pausas, hasta, probados: [...(prev.probados || []), probado].slice(-6) } } });
    panel.classList.remove('mal'); void panel.offsetWidth; panel.classList.add('mal');
    const quedan = MAX - fallos;
    msg.replaceChildren(h('p', { class: 'aviso mal' }, `Último intento: ${probado}. `, hasta ? 'Hagan una pausa y revisen las pruebas.' : `Les ${quedan === 1 ? 'queda 1 intento' : `quedan ${quedan} intentos`} antes de una pausa.`));
    if (numerico) { valor = ''; pintar(); }
    actualizar();
    msg.scrollIntoView({ block: 'nearest', behavior: reducirMovimiento ? 'auto' : 'smooth' });
  }
  const ctl = { hecha: false, trabada, intentar,
    digito: d => { if (valor.length < 14) { valor += d; Sonido.tecla(); pintar(); } },
    borrar: () => { valor = valor.slice(0, -1); Sonido.tecla(); pintar(); } };

  if (numerico) {
    visor = h('div', { class: 'visor vacio', role: 'status', 'aria-label': 'Código ingresado' }, h('span', { class: 'led', 'aria-hidden': 'true' }), h('span', { class: 'digitos', 'data-formato': /\(HHMM/i.test(cand.pregunta) ? 'HHMM' : null }));
    const tecla = (contenido, fn, clase = '', etiqueta) => h('button', { class: 'tecla ' + clase, 'aria-label': etiqueta, onclick: () => { Sonido.vibra(8); fn(); } }, contenido);
    const teclas = [...'123456789'].map(d => tecla(d, () => ctl.digito(d), '', d));
    teclas.push(tecla(icono('borrar'), () => ctl.borrar(), 'borrar', 'Borrar'), tecla('0', () => ctl.digito('0'), '', '0'), tecla('Abrir', () => { Sonido.tecla(); intentar(); }, 'abrir', 'Abrir'));
    panel = h('div', { class: 'panel-cerradura' }, visor, h('div', { class: 'teclas' }, teclas));
    ctl.panel = panel;
    if (!cerraduras.length) { document.addEventListener('keydown', teclasFisicas); limpiezas.push(() => document.removeEventListener('keydown', teclasFisicas)); }
    cerraduras.push(ctl);
    const activar = () => { ultimaCerr = ctl; cerraduras.forEach(c => c.panel.classList.toggle('activa', c === ctl)); };
    panel.addEventListener('pointerdown', activar);
    if (!ultimaCerr) { ultimaCerr = ctl; panel.classList.add('activa'); }
  } else {
    const entrada = h('input', { type: 'text', class: 'campo-escrito', autocomplete: 'off', autocapitalize: 'off', spellcheck: 'false', 'aria-label': 'Respuesta', placeholder: 'escriban la respuesta' });
    entrada.addEventListener('input', () => { valor = entrada.value; Sonido.tecla(); });
    entrada.addEventListener('keydown', e => { if (e.key === 'Enter') intentar(); });
    panel = h('div', { class: 'panel-escrito' }, entrada, h('button', { class: 'principal', onclick: intentar }, 'Probar'));
  }

  // ayudas: aparecen con el tiempo (no se pueden saltear)
  const espera = (caso.espera_ayuda_min ?? 8) * 60000;
  btnAyuda.onclick = () => {
    const p = progreso(caso.id);
    guardar(caso.id, { ayudas: { ...p.ayudas, [key]: (p.ayudas[key] || 0) + 1 } });
    Sonido.papel(); actualizar();
  };

  function actualizar() {
    const p = progreso(caso.id), resto = bloqueoRestante(p, key), bloqueada = resto > 0;
    panel.classList.toggle('trabada', bloqueada);
    panel.querySelectorAll('button, input').forEach(b => { b.disabled = bloqueada; });
    if (bloqueada !== estabaBloq) {
      estabaBloq = bloqueada;
      bloqueoSello.replaceChildren(...(bloqueada ? [h('div', { class: 'bloqueo' }, sello('Bloqueado', 'rojo'), textoBloq)] : []));
      if (!bloqueada && /pausa/i.test(msg.textContent)) msg.replaceChildren();
    }
    if (bloqueada) textoBloq.textContent = `Esperen ${mmss(resto)}. Aprovechen para releer las fojas.`;
    const probados = estado().probados || [];
    historial.hidden = !probados.length;
    historial.textContent = probados.length ? 'Ya probaron: ' + probados.join(', ') + '.' : '';
    const f = estado().fallos || 0;
    [...pips.children].forEach((x, k) => { x.className = k < f ? 'usado' : ''; });
    pips.setAttribute('aria-label', `Intentos usados: ${f} de ${MAX}`);

    const usadas = p.ayudas[key] || 0;
    if (usadas !== mostradas) {
      mostradas = usadas;
      ayudasBox.replaceChildren(...cand.ayudas.slice(0, usadas).map((t, k) => h('p', { class: 'ayuda' }, h('b', {}, `Ayuda ${k + 1}. `), t)));
    }
    if (usadas >= cand.ayudas.length) { btnAyuda.style.display = 'none'; return; }
    const faltan = (p.abierto[cap.id] || Date.now()) + (usadas + 1) * espera - Date.now();
    btnAyuda.disabled = faltan > 0;
    btnAyuda.textContent = faltan > 0 ? `Ayuda ${usadas + 1} en ${mmss(faltan)}` : `Pedir ayuda (${usadas + 1} de ${cand.ayudas.length})`;
  }
  tickFns.push(actualizar);

  const sec = h('section', { class: 'hoja planilla', id: 'cand-' + cap.id + '-' + cand.id },
    h('p', { class: 'pregunta' }, h('span', { class: 'ico-candado' }, icono('candado')), cand.pregunta),
    bloqueoSello, panel, pips, msg, historial, h('div', { class: 'fila' }, btnAyuda), ayudasBox);
  actualizar();
  return sec;
}

function tituloDeCuerpo(i, titulo) {
  Sonido.sello();
  const ov = h('div', { class: 'titulo-cuerpo', onclick: () => ov.remove() },
    h('span', { class: 'romano enorme' }, romano(i + 1)), h('p', { class: 'tc-titulo' }, titulo), h('p', { class: 'titulo-cuerpo-pie' }, 'Toquen para entrar'));
  document.body.append(ov);
  if (!reducirMovimiento) {
    setTimeout(() => ov.classList.add('sale'), 2400);
    setTimeout(() => ov.remove(), 2650);
  }
}

function vistaCapitulo(id, i, mantener = false) {
  nuevaVista();
  enCuerpo = true; ultimoCuerpo[id] = i;
  const caso = getCaso(id), cap = caso.capitulos[i];
  let p = progreso(id);
  const primeraVez = !p.abierto[cap.id];
  if (primeraVez) guardar(id, { abierto: { ...p.abierto, [cap.id]: Date.now() } });
  p = progreso(id);
  const completo = capCompleto(cap, p);
  const esUltimo = i === caso.capitulos.length - 1;
  const rerender = () => vistaCapitulo(id, i, true);
  const reveladas = cap.candados.filter(c => p.resueltos.includes(kCand(cap, c)) && c.revela?.guion);
  const pendientes = cap.candados.filter(c => !c.opcional && !p.resueltos.includes(kCand(cap, c))).length;
  anclajes = { id, refrescar: null };
  const base = new Set(cap.pistas);
  const resumen = () => h('div', { class: 'resumen-candados' }, h('span', {}, `Candados: ${cap.candados.length - pendientes} de ${cap.candados.length} resueltos`),
    h('div', { class: 'chips' }, cap.candados.map((c, k) => {
      const hecho = p.resueltos.includes(kCand(cap, c));
      return h('button', { class: 'chip' + (hecho ? ' hecho' : ''), 'aria-label': `Ir al candado ${k + 1}${hecho ? ' (resuelto)' : ''}`,
        onclick: () => document.getElementById('cand-' + cap.id + '-' + c.id)?.scrollIntoView({ behavior: reducirMovimiento ? 'auto' : 'smooth', block: 'start' }) }, String(k + 1));
    })));

  montar([
    barra('Expediente', () => vistaCaso(id), 'Expte. ' + nroExpte(caso)),
    h('header', { class: 'cabecera-cuerpo' }, h('span', { class: 'romano grande' }, romano(i + 1)), h('h1', {}, cap.titulo)),
    h('div', { class: 'hoja' }, acta(caso, cap.id, cap.guion, 'Escuchar la escena', `${romano(i + 1)}. ${cap.titulo}`)),
    reveladas.map(c => h('div', { class: 'hoja' }, acta(caso, `${cap.id}-${c.id}`, c.revela.guion, 'Escuchar lo nuevo', cap.titulo))),
    h('h2', {}, 'Fojas de este cuerpo'),
    h('button', { class: 'contador-nuevas', hidden: true, onclick: () => document.querySelector('.foja-hoja[data-nueva]')?.scrollIntoView({ block: 'center', behavior: reducirMovimiento ? 'auto' : 'smooth' }) }),
    h('p', { class: 'progreso' }, 'Toquen una foja para levantarla. ', h('button', { class: 'texto', onclick: () => document.getElementById('candados')?.scrollIntoView({ behavior: reducirMovimiento ? 'auto' : 'smooth', block: 'start' }) }, 'Ir a los candados')),
    h('div', { class: 'pila' }, pistasDeCap(cap, p).map(pid => hoja(caso, pid, !base.has(pid)))),
    h('div', { class: 'fila' }, h('button', { class: 'secundario', onclick: () => imprimir(caso, pistasDeCap(cap, p)) }, 'Imprimir las fojas')),
    h('h2', { id: 'candados' }, 'Para avanzar'),
    resumen(),
    panelAncladas(caso, 'h3'),
    cap.candados.map(c => planilla(caso, cap, c, rerender)),
    completo ? h('div', { class: 'cierre-cuerpo' },
      h('button', { class: 'principal ancho', onclick: () => { Sonido.papel(); esUltimo ? vistaAcusacion(id) : vistaCapitulo(id, i + 1); } },
        esUltimo ? 'Presentar la acusación' : `Pasar al cuerpo ${romano(i + 2)}`)) : null,
    dock(id, 'cuerpos')
  ], mantener);
  nuevas = new Set();
  selladas = new Set();
  hayNuevas();

  // recién abierto un candado: se centra la tarjeta para ver caer el sello y lo que se sumó
  const recien = $app.querySelector('.planilla .sello.cae');
  if (recien) recien.closest('.planilla').scrollIntoView({ block: 'center', behavior: 'auto' });

  if (primeraVez && !mantener) tituloDeCuerpo(i, cap.titulo);
}

/* ---------- archivo, legajos, cuaderno, clave ---------- */
function vistaArchivo(id) {
  nuevaVista();
  anclajes = { id, refrescar: null };
  const caso = getCaso(id), p = progreso(id), abiertos = capsAbiertos(caso, p);
  const secs = secretosVisibles(caso, p);
  const todas = [...caso.capitulos.slice(0, abiertos).flatMap(c => pistasDeCap(c, p)), ...secs.flatMap(s => s.pistas || [])];
  montar([
    barra('Expediente', () => vistaCaso(id), 'Expte. ' + nroExpte(caso)),
    h('h1', { class: 'titulo-vista' }, 'Archivo de pruebas'),
    h('p', { class: 'progreso' }, `${todas.length} fojas reunidas. Toquen una para levantarla.`),
    caso.capitulos.slice(0, abiertos).map((cap, i) => [
      h('h2', {}, `Cuerpo ${romano(i + 1)}. ${cap.titulo}`), h('div', { class: 'pila' }, pistasDeCap(cap, p).map(pid => hoja(caso, pid)))]),
    secs.length ? [h('h2', {}, 'Claves de archivo'), h('div', { class: 'pila' }, secs.map(s => (s.pistas || []).map(x => hoja(caso, x))))] : null,
    h('button', { class: 'secundario ancho', onclick: () => imprimir(caso, todas) }, 'Imprimir todo el archivo'),
    dock(id, 'archivo')
  ]);
}

function vistaFichas(id) {
  nuevaVista();
  const caso = getCaso(id), p = progreso(id), abiertos = capsAbiertos(caso, p);
  const gente = Object.entries(caso.personajes).filter(([k, v]) => v.rol && k !== 'detective' && k !== 'narrador');
  montar([
    barra('Expediente', () => vistaCaso(id), 'Expte. ' + nroExpte(caso)),
    h('h1', { class: 'titulo-vista' }, 'Sospechosos'),
    gente.map(([, v], n) => h('section', { class: 'legajo' },
      h('div', { class: 'legajo-cab' },
        h('div', { class: 'monograma chico', 'aria-hidden': 'true' }, iniciales(v.nombre)),
        h('div', {}, h('span', { class: 'legajo-nro' }, 'Legajo ' + String(n + 1).padStart(2, '0')),
          h('h2', {}, v.nombre), h('p', { class: 'legajo-rol' }, v.rol))),
      (v.ficha || []).filter(f => (f.desde || 1) <= abiertos).map(f => h('p', { class: 'dato' }, f.texto)))),
    dock(id, 'personas')
  ]);
}

function vistaNotas(id) {
  nuevaVista();
  const caso = getCaso(id);
  const area = h('textarea', { class: 'cuaderno', 'aria-label': 'Cuaderno del detective', placeholder: 'Horas, contradicciones, sospechas…' });
  area.value = progreso(id).notas;
  area.addEventListener('input', () => guardar(id, { notas: area.value }));
  montar([barra('Expediente', () => vistaCaso(id), 'Expte. ' + nroExpte(caso)), h('h1', { class: 'titulo-vista' }, 'Cuaderno'),
    h('p', { class: 'progreso' }, 'Se guarda solo en este celular.'), area, dock(id, 'cuaderno')]);
}

function vistaClave(id) {
  nuevaVista();
  anclajes = { id, refrescar: null };
  const caso = getCaso(id), p = progreso(id), abiertos = capsAbiertos(caso, p);
  const msg = h('div', { 'aria-live': 'polite' });
  const entrada = h('input', { type: 'text', class: 'campo-escrito', autocomplete: 'off', autocapitalize: 'off', spellcheck: 'false', 'aria-label': 'Clave de archivo', placeholder: 'clave' });
  entrada.addEventListener('input', () => Sonido.tecla());
  const probar = () => {
    const v = normalizar(entrada.value);
    const s = (caso.secretos || []).find(x => normalizar(x.codigo) === v && (x.desde || 1) <= abiertos);
    if (!s) { Sonido.error(); Sonido.vibra([50, 40, 50]); msg.replaceChildren(h('p', { class: 'aviso mal' }, 'No coincide. Esa clave no abre nada todavía.')); return; }
    Sonido.abrir(); Sonido.vibra(20);
    const actual = progreso(id);
    if (!actual.secretos.includes(s.id)) guardar(id, { secretos: [...actual.secretos, s.id] });
    (s.pistas || []).forEach(x => nuevas.add(x));
    msg.replaceChildren(h('p', { class: 'aviso bien' }, s.titulo + '. Se agregó al archivo.'),
      ...(s.guion ? [h('div', { class: 'hoja' }, acta(caso, 'sec-' + s.id, s.guion, 'Escuchar', s.titulo))] : []),
      h('div', { class: 'pila' }, (s.pistas || []).map(x => hoja(caso, x))));
    nuevas = new Set();
    entrada.value = '';
  };
  entrada.addEventListener('keydown', e => { if (e.key === 'Enter') probar(); });
  montar([
    barra('Expediente', () => vistaCaso(id), 'Expte. ' + nroExpte(caso)),
    h('h1', { class: 'titulo-vista' }, 'Clave de archivo'),
    h('section', { class: 'hoja clave' },
      h('p', { class: 'pregunta' }, 'Teléfonos, internos, años, contraseñas: si una pista tiene un dato que parece una llave, pruébenlo acá.'),
      h('p', { class: 'ejemplos' }, 'Por ejemplo: el teléfono de una tarjeta, el interno de una agenda o el año de una placa.'),
      h('div', { class: 'panel-escrito' }, entrada, h('button', { class: 'principal', onclick: probar }, 'Probar clave')), msg,
      h('p', { class: 'claves-abiertas' }, secretosVisibles(caso, p).length ? 'Claves abiertas: ' + secretosVisibles(caso, p).map(s => s.titulo).join('; ') + '.' : 'Todavía no abrieron ninguna clave.')),
    panelAncladas(caso, 'h2'),
    dock(id, 'llave')
  ]);
}

/* ---------- acusación ---------- */
function vistaAcusacion(id) {
  const caso = getCaso(id), p = progreso(id);
  if (p.resuelto) return mostrarSolucion(caso);
  nuevaVista();
  const sospechosos = Object.entries(caso.personajes).filter(([k, v]) => v.rol && k !== 'detective' && k !== 'narrador');
  const preguntas = [
    { pregunta: '¿Quién lo hizo?', opciones: sospechosos.map(([, v]) => `${v.nombre}, ${v.rol.toLowerCase()}`), mono: sospechosos.map(([, v]) => iniciales(v.nombre)), correcta: sospechosos.findIndex(([k]) => k === caso.solucion.culpable) },
    ...(caso.solucion.preguntas || [])
  ];
  const elegidas = new Array(preguntas.length).fill(null);
  const msg = h('div', { 'aria-live': 'polite' });
  const contador = h('p', { class: 'contador', 'aria-live': 'polite' }, `0 de ${preguntas.length} respondidas`);
  const contar = () => { contador.textContent = `${elegidas.filter(e => e !== null).length} de ${preguntas.length} respondidas`; };

  montar([
    barra('Expediente', () => vistaCaso(id), 'Expte. ' + nroExpte(caso)),
    h('h1', { class: 'titulo-vista' }, 'Escrito de acusación'),
    h('p', { class: 'progreso' }, 'Pónganse de acuerdo antes de firmar. El caso se cierra solo si todas las respuestas son correctas.'),
    preguntas.map((q, n) => h('fieldset', { class: 'hoja punto' },
      h('legend', {}, q.pregunta),
      q.opciones.map((o, k) => h('label', { class: 'opcion' },
        h('input', { type: 'radio', name: 'q' + n, onchange: e => { elegidas[n] = k; Sonido.tecla(); contar(); const f = e.target.closest('fieldset'); f?.classList.remove('falta'); f?.querySelector('.sin-resp')?.remove(); } }),
        h('span', { class: 'casilla', 'aria-hidden': 'true' }),
        q.mono ? h('span', { class: 'monograma mini', 'aria-hidden': 'true' }, q.mono[k]) : null,
        h('span', {}, o))))),
    contador,
    h('button', { class: 'principal ancho', onclick: () => {
      if (elegidas.includes(null)) {
        Sonido.error();
        const faltan = elegidas.map((e, n) => (e === null ? n : -1)).filter(n => n >= 0);
        const hojas = document.querySelectorAll('fieldset.hoja');
        hojas.forEach((f, n) => { f.classList.toggle('falta', elegidas[n] === null); f.querySelector('.sin-resp')?.remove(); if (elegidas[n] === null) f.prepend(h('p', { class: 'aviso mal sin-resp', role: 'alert' }, 'Sin responder')); });
        msg.replaceChildren(h('div', { class: 'hoja' }, h('p', { class: 'aviso mal' }, `Falta responder: ${faltan.map(n => n + 1).join(', ')}.`)));
        hojas[faltan[0]]?.scrollIntoView({ block: 'center', behavior: reducirMovimiento ? 'auto' : 'smooth' });
        hojas[faltan[0]]?.querySelector('input')?.focus({ preventScroll: true });
        return;
      }
      const ok = elegidas.filter((e, n) => e === preguntas[n].correcta).length;
      if (ok === preguntas.length) { guardar(id, { resuelto: true }); selladas.add('cierre'); mostrarSolucion(caso); }
      else { Sonido.error(); Sonido.vibra([60, 40, 60]); msg.replaceChildren(h('div', { class: 'hoja' }, h('div', { class: 'bloqueo' }, sello('Rechazado', 'rojo', 'cae'), h('span', {}, 'Algo no cierra: vuelvan a las pruebas.')))); setTimeout(() => Sonido.sello(), 180); }
    } }, 'Firmar y presentar'),
    msg,
    dock(id, null)
  ]);
}

function mostrarSolucion(caso) {
  nuevaVista();
  const s = caso.solucion, culpable = caso.personajes[s.culpable];
  const cae = selladas.has('cierre');
  montar([
    barra('Casos', vistaInicio, 'Expte. ' + nroExpte(caso)),
    h('section', { class: 'hoja cierre' },
      sello('Caso cerrado', 'violeta', 'grande' + (cae ? ' cae' : '')),
      h('h1', {}, culpable.nombre),
      h('p', {}, h('b', {}, 'Motivo. '), s.motivo),
      h('p', {}, h('b', {}, 'Método. '), s.metodo)),
    h('h2', {}, 'Cómo fue'),
    h('div', { class: 'hoja' }, acta(caso, 'solucion', s.explicacion, 'Escuchar la resolución', 'Cómo fue')),
    h('button', { class: 'principal ancho', onclick: vistaInicio }, 'Volver al archivo')
  ]);
  if (cae) setTimeout(() => { Sonido.sello(); Sonido.vibra([60, 30, 60]); }, reducirMovimiento ? 0 : 180);
  selladas = new Set();
}

/* ---------- impresión ---------- */
function imprimir(caso, ids) {
  $print.replaceChildren(
    h('div', { class: 'print-cab' }, `${caso.titulo} · Expediente ${nroExpte(caso)}`),
    ...ids.map(pid => {
      const pista = caso.pistas[pid];
      return h('div', { class: 'print-pista' },
        h('h3', {}, pista.titulo),
        pista.contenido.map(l => h('p', { class: pista.tipo === 'documento' ? '' : 'desc' }, l)),
        h('div', { class: 'print-foja' }, 'Fs. ' + foja(caso, pid)));
    }));
  window.print();
}

/* ================= arranque ================= */
(async function () {
  document.title = NOMBRE;
  Luz.init();
  // con el teclado del celular abierto, el dock se esconde para no tapar lo que se escribe
  addEventListener('focusin', e => { if (e.target.matches?.('input[type=text], input[type=tel], textarea')) document.body.classList.add('tecleando'); });
  addEventListener('focusout', () => document.body.classList.remove('tecleando'));
  try {
    await Narrador.init();
    const archivos = await getJSON('casos/index.json');
    for (const a of archivos) CASOS.push({ archivo: a, caso: await getJSON('casos/' + a) });
    vistaEntrada();
  } catch (e) {
    $app.replaceChildren(h('div', { class: 'hoja' }, h('p', { class: 'aviso mal' }, 'No se pudieron cargar los casos. Abrí la app con un servidor (ver LEEME.md). ' + e.message)));
  }
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
})();
