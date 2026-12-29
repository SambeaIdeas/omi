// La Voz de Iberia · el único sitio donde se dibuja el periódico.
//
// Antes lo armaba _construir.py y el HTML salía ya montado. Al poder escribir
// números desde la web hacía falta dibujarlo también en el navegador, y tener
// DOS plantillas del mismo periódico es la forma segura de que se separen. Así
// que la plantilla está aquí y solo aquí: _construir.py deja el hueco vacío.
//
// De dónde salen los datos, por este orden:
//   1. Firestore (voz/actual) — lo último que publicó la redacción
//   2. voz.json — el número que venía con el sitio, por si Firestore no contesta
//
// Se usa la API REST de Firestore, no el SDK: es un solo fetch de unos pocos
// kilobytes, y esta página la lee cualquiera. Cargar el SDK entero para leer un
// documento sería castigar a todos los lectores.

const PROYECTO = 'omi-cuentas';
const REST = 'https://firestore.googleapis.com/v1/projects/' + PROYECTO
           + '/databases/(default)/documents/voz/actual';

function esc(t) {
  return String(t == null ? '' : t)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

// Firestore REST devuelve los valores envueltos: {stringValue:"x"}, {arrayValue:…}
function crudo(v) {
  if (v == null) return null;
  if ('stringValue'  in v) return v.stringValue;
  if ('integerValue' in v) return Number(v.integerValue);
  if ('doubleValue'  in v) return v.doubleValue;
  if ('booleanValue' in v) return v.booleanValue;
  if ('nullValue'    in v) return null;
  if ('arrayValue'   in v) return (v.arrayValue.values || []).map(crudo);
  if ('mapValue'     in v) return campos(v.mapValue.fields || {});
  return null;
}
function campos(f) {
  const o = {};
  for (const k in f) o[k] = crudo(f[k]);
  return o;
}

function hueco(texto, etiqueta) {
  const t = (texto || '').trim();
  return t ? esc(t) : '<span class="voz-hueco">' + esc(etiqueta) + '</span>';
}

// Se aplica SOBRE TEXTO YA ESCAPADO: esc() ha neutralizado cualquier etiqueta,
// asi que las unicas que salen son las que ponemos aqui. El periodico se publica
// desde un formulario web; admitir HTML crudo seria un agujero.
function realce(t) {
  return t.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
}

function parrafos(lista, etiqueta) {
  const l = (lista || []).map(p => (p || '').trim()).filter(Boolean);
  if (!l.length) {
    return '<p class="vacio"><span class="voz-hueco">' + esc(etiqueta) + '</span></p>';
  }
  return l.map(p => '<p>' + realce(esc(p)) + '</p>').join('\n        ');
}

function pieza(d, clase, titClase, etiq) {
  d = d || {};
  const p = [];
  if (d.seccion || etiq) p.push('<span class="voz-sec">' + esc(d.seccion || etiq) + '</span>');
  const ante = (d.antetitulo || '').trim();
  if (ante) p.push('<p class="voz-ante">' + esc(ante) + '</p>');
  p.push('<h2 class="' + titClase + '">' + hueco(d.titular, 'Titular') + '</h2>');
  const ent = (d.entradilla || '').trim();
  if (ent) p.push('<p class="voz-entra">' + esc(ent) + '</p>');
  const f = (d.firma || '').trim(), lu = (d.lugar || '').trim();
  if (f || lu) {
    p.push('<p class="voz-firma"><span>' + esc(f || 'Sin firmar') + '</span>'
           + (lu ? ' · ' + esc(lu) : '') + '</p>');
  }
  p.push('<div class="voz-cuerpo">' + parrafos(d.cuerpo, 'Cuerpo del texto') + '</div>');
  return '<article class="' + clase + '">' + p.join('\n        ') + '</article>';
}

export function pinta(v) {
  v = v || {};
  const rec = v.recuadro || {};
  const breves = (v.breves || []).map(b =>
      '<div class="voz-breve"><h3 class="voz-tit3">' + hueco(b.titular, 'Breve')
      + '</h3><p>' + ((b.texto || '').trim() ? esc(b.texto.trim())
          : '<span class="voz-hueco">Texto del breve</span>') + '</p></div>'
    ).join('\n          ') || '<p><span class="voz-hueco">Sin breves</span></p>';

  const lineas = (rec.lineas || []).map(l =>
      '<li>' + ((l || '').trim() ? esc(l.trim())
          : '<span class="voz-hueco">Línea pendiente</span>') + '</li>'
    ).join('\n            ') || '<li><span class="voz-hueco">Sin contenido</span></li>';

  const secundarias = (v.secundarias || [])
      .map(s => pieza(s, 'voz-pieza voz-col2', 'voz-tit2', 'Actualidad')).join('\n      ');

  return `
  <header class="voz-cab">
    <p class="voz-orla">Órgano de prensa · Organización de Micronaciones Ibéricas</p>
    <h1 class="voz-nombre">La <em>Voz</em> de Iberia</h1>
    <p class="voz-lema">${esc(v.lema || '')}</p>
    <hr class="voz-filete">
    <div class="voz-data">
      <span>Número ${esc(v.numero == null ? 1 : v.numero)}</span>
      <span><b>${(v.fecha || '').trim() ? esc(v.fecha.trim()) : 'Sin fechar'}</b></span>
      <span>Edición de los viernes</span>
    </div>
    <hr class="voz-filete2">
  </header>

  <div class="voz-rej">
    <main class="voz-main">
      ${pieza(v.portada, 'voz-col2', 'voz-tit', 'En portada')}
      ${secundarias}
    </main>

    <aside class="voz-lat">
      <div class="voz-caja">
        <h3>${esc(rec.titulo || 'El Parlamento esta semana')}</h3>
        <ul>
            ${lineas}
        </ul>
      </div>

      <div>
        <span class="voz-sec">Breves</span>
          ${breves}
      </div>

      <div class="voz-op">
        ${pieza(v.columna, '', 'voz-tit2', 'Opinión')}
      </div>
    </aside>
  </div>

  <footer class="voz-pie">
    <p><strong>La Voz de Iberia</strong> se publica los viernes. Lo que mandan las
    delegaciones entra en el número siguiente.<br>
    ¿Tenéis algo que contar? Escribid a la Secretaría o abrid una ficha en el portal.</p>
  </footer>`;
}

export async function cargaNumero() {
  try {
    const r = await fetch(REST, { cache: 'no-store' });
    if (r.ok) {
      const d = await r.json();
      if (d && d.fields) return campos(d.fields);
    }
  } catch (e) { /* abajo lo intentamos con el del sitio */ }
  try {
    const r = await fetch('voz.json', { cache: 'no-store' });
    if (r.ok) {
      const d = await r.json();
      const limpio = {};
      for (const k in d) if (!k.startsWith('_')) limpio[k] = d[k];
      return limpio;
    }
  } catch (e) { /* sin datos */ }
  return {};
}

export async function monta(raiz) {
  raiz.innerHTML = pinta(await cargaNumero());
}
