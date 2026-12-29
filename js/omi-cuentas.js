// ----------------------------------------------------------------------
//  OMI-Cuentas · entrada y panel de delegación
//
//  Este archivo NO protege nada: cualquiera puede leerlo y reescribirlo en
//  su navegador. Es solo la interfaz. Quien impide que una delegación toque
//  la ficha de otra es firestore.rules, en el servidor de Firebase.
// ----------------------------------------------------------------------
import { CONFIG, SIN_CONFIGURAR } from './firebase-config.js';

const SDK = 'https://www.gstatic.com/firebasejs/10.14.1/';

export const CAMPOS = [
  ['oficial',    'Nombre oficial completo', 'texto'],
  ['capital',    'Capital o capitales',     'texto'],
  ['region',     'Territorio reivindicado', 'area'],
  ['lenguas',    'Lenguas oficiales',       'texto'],
  ['diputados',  'Diputados acreditados',   'cifra'],
  ['diputado',   'Nombre del diputado',     'texto'],
  ['jefe',       'Jefe de Estado',          'texto'],
  ['gobierno',   'Forma de gobierno',       'texto'],
  ['lema',       'Lema',                    'texto'],
  ['fundacion',  'Fecha de fundación',      'texto'],
  ['moneda',     'Moneda',                  'texto'],
  ['habitantes', 'Habitantes',              'cifra'],
  ['norma',      'Norma fundamental',       'texto'],
  ['territorios','Territorios internos',    'area'],
  ['patrona',    'Patrón o patrona',        'texto'],
  ['deporte',    'Deporte nacional',        'texto'],
  ['web',        'Sitio web',               'texto'],
  ['contacto',   'Contacto de la delegación','texto'],
  ['notas',      'Notas para la Secretaría','area'],
];

// Campos que no se publican en el portal.
export const RESERVADOS = new Set(['contacto', 'notas']);

let app, auth, db, F;

export async function arranca() {
  if (SIN_CONFIGURAR) throw new Error('sin-configurar');
  const [a, u, f] = await Promise.all([
    import(SDK + 'firebase-app.js'),
    import(SDK + 'firebase-auth.js'),
    import(SDK + 'firebase-firestore.js'),
  ]);
  app  = a.initializeApp(CONFIG);
  auth = u.getAuth(app);
  db   = f.getFirestore(app);
  F = { ...u, ...f };
  await u.setPersistence(auth, u.browserSessionPersistence);
  return { auth, db, F };
}

export function aviso(caja, texto, tipo) {
  caja.textContent = texto;
  caja.className = 'cu-aviso cu-' + (tipo || 'info');
  caja.hidden = false;
}

// Los mensajes de Firebase vienen en inglés y son crípticos.
export function enCastellano(err) {
  const c = (err && err.code) || '';
  if (c.includes('invalid-credential') || c.includes('wrong-password')
      || c.includes('user-not-found'))      return 'Correo o contraseña incorrectos.';
  if (c.includes('invalid-email'))          return 'Ese correo no tiene buena forma.';
  if (c.includes('too-many-requests'))      return 'Demasiados intentos. Prueba dentro de un rato.';
  if (c.includes('network-request-failed')) return 'Sin conexión con Firebase.';
  if (c.includes('weak-password'))          return 'La contraseña nueva es demasiado corta: mínimo seis caracteres.';
  if (c.includes('requires-recent-login'))  return 'Por seguridad, vuelve a entrar antes de cambiar la contraseña.';
  if (c.includes('permission-denied'))      return 'Tu cuenta no tiene permiso sobre esa ficha.';
  return 'Algo ha fallado' + (c ? ' (' + c + ')' : '') + '.';
}

// Qué estado representa quien ha entrado. Lo dice el servidor, no la página.
export async function estadoDe(uid) {
  const d = await F.getDoc(F.doc(db, 'usuarios', uid));
  return d.exists() ? (d.data().estado || null) : null;
}

// Vincula la cuenta con el estado que pidió al registrarse. Solo cuaja si la
// Secretaría registró este correo para ese estado: lo decide el servidor.
// Se hace en el PRIMER ACCESO, no al registrarse: las reglas exigen el correo
// confirmado, y al crear la cuenta todavía no lo está.
export async function vincula(usuario) {
  const estado = (usuario.displayName || '').trim();
  if (!estado) return null;
  try {
    await F.setDoc(F.doc(db, 'usuarios', usuario.uid),
                   { estado: estado, correo: usuario.email, alta: F.serverTimestamp() });
    return estado;
  } catch (e) {
    return null;           // sin invitación: queda pendiente de la Secretaría
  }
}

export function estadoPedido(usuario) {
  return (usuario && usuario.displayName || '').trim() || null;
}

export async function leeFicha(estado) {
  const d = await F.getDoc(F.doc(db, 'fichas', estado));
  return d.exists() ? d.data() : {};
}

export async function guardaFicha(estado, datos) {
  const limpio = {};
  for (const [k, v] of Object.entries(datos)) {
    const s = (v || '').trim();
    if (s) limpio[k] = s;
  }
  limpio.actualizado = F.serverTimestamp();
  await F.setDoc(F.doc(db, 'fichas', estado), limpio, { merge: false });
}


// ----------------------------------------------------------------------
//  El ojo de «mostrar la contraseña»
//
//  Se engancha al importar el módulo, no dentro de arranca(), por dos
//  razones: si Firebase falla el formulario sigue siendo usable, y así
//  ninguna página nueva se queda sin ojo porque a nadie se le ocurrió
//  llamarlo. Todas las páginas de cuentas importan este módulo.
// ----------------------------------------------------------------------
const OJO = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" '
  + 'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
  + '<path d="M1.8 12S5.5 5.2 12 5.2 22.2 12 22.2 12 18.5 18.8 12 18.8 1.8 12 1.8 12Z"/>'
  + '<circle cx="12" cy="12" r="3.1"/></svg>';

const OJO_TACHADO = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" '
  + 'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
  + '<path d="M9.9 5.5A8.6 8.6 0 0 1 12 5.2c6.5 0 10.2 6.8 10.2 6.8a17 17 0 0 1-3 3.9"/>'
  + '<path d="M6.3 7.3A17 17 0 0 0 1.8 12S5.5 18.8 12 18.8c1.7 0 3.2-.5 4.5-1.1"/>'
  + '<path d="M10.1 10.2a3.1 3.1 0 0 0 4.2 4.3"/><path d="M3 3l18 18"/></svg>';

export function ponOjos(raiz) {
  const donde = raiz || document;
  for (const campo of donde.querySelectorAll('input[type="password"]')) {
    if (campo.dataset.ojo) continue;
    campo.dataset.ojo = '1';

    const caja = document.createElement('div');
    caja.className = 'cu-clave';
    campo.parentNode.insertBefore(caja, campo);
    caja.appendChild(campo);

    const bot = document.createElement('button');
    bot.type = 'button';              // si no, envía el formulario
    bot.className = 'cu-ojo';
    bot.innerHTML = OJO;
    bot.setAttribute('aria-label', 'Mostrar la contraseña');
    bot.setAttribute('aria-pressed', 'false');

    bot.addEventListener('click', () => {
      const visible = campo.type === 'text';
      campo.type = visible ? 'password' : 'text';
      bot.innerHTML = visible ? OJO : OJO_TACHADO;
      bot.setAttribute('aria-pressed', String(!visible));
      bot.setAttribute('aria-label', visible ? 'Mostrar la contraseña' : 'Ocultar la contraseña');
      campo.focus();
    });

    caja.appendChild(bot);
  }
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => ponOjos());
} else {
  ponOjos();
}


// Cambiar la contraseña sin salir de la página. Firebase exige un acceso
// reciente para esto, así que primero se vuelve a autenticar con la actual:
// de paso, impide que alguien cambie la contraseña en una sesión abierta y
// olvidada en un ordenador ajeno.
export async function cambiaClave(auth, F, actual, nueva) {
  const u = auth.currentUser;
  if (!u) throw new Error('sin-sesion');
  const cred = F.EmailAuthProvider.credential(u.email, actual);
  await F.reauthenticateWithCredential(u, cred);
  await F.updatePassword(u, nueva);
}


// ----------------------------------------------------------------------
//  La Secretaría
//
//  No hay manera de preguntar «¿soy administrador?»: la colección que lo
//  dice está cerrada a la web a propósito, para que un administrador no
//  pueda nombrar a otro. Así que el permiso se comprueba intentándolo y
//  contesta el servidor, que es quien manda. Si alguien reescribe esta
//  página en su navegador para saltarse la comprobación, lo único que
//  consigue es ver un formulario que no le va a funcionar.
// ----------------------------------------------------------------------
export async function soySecretaria() {
  try {
    await F.getDocs(F.query(F.collection(db, 'invitaciones'), F.limit(1)));
    return true;
  } catch (e) {
    if ((e && e.code) === 'permission-denied') return false;
    throw e;
  }
}

export async function leeInvitaciones() {
  const r = await F.getDocs(F.collection(db, 'invitaciones'));
  const m = new Map();
  r.forEach(d => m.set(d.id, (d.data() || {}).correo || ''));
  return m;
}

// Qué cuentas hay vinculadas, por estado. `usuarios` lleva el uid por nombre,
// así que hay que mirar dentro para saber de qué estado es cada una.
export async function leeAltas() {
  const r = await F.getDocs(F.collection(db, 'usuarios'));
  const m = new Map();
  r.forEach(d => {
    const v = d.data() || {};
    if (v.estado) m.set(v.estado, v.correo || '');
  });
  return m;
}

export async function leeFichasPuestas() {
  const r = await F.getDocs(F.collection(db, 'fichas'));
  const s = new Set();
  r.forEach(d => s.add(d.id));
  return s;
}

export async function altaInvitacion(estado, correo) {
  await F.setDoc(F.doc(db, 'invitaciones', estado), {
    correo: correo.trim().toLowerCase(),
    alta: F.serverTimestamp(),
    por: auth.currentUser ? auth.currentUser.email : '',
  });
}

// Para corregir un correo mal escrito. No desvincula a quien ya tenga cuenta:
// `usuarios` no se puede modificar ni borrar desde la web.
export async function bajaInvitacion(estado) {
  await F.deleteDoc(F.doc(db, 'invitaciones', estado));
}


// ----------------------------------------------------------------------
//  Reuniones convocadas
//
//  La sala se inventa aquí y no se publica en ninguna página: vive en el
//  documento de la convocatoria, que solo leen las delegaciones con cuenta.
//  Quien tenga el nombre de la sala puede entrar en la llamada, así que el
//  nombre ES la llave, y por eso lleva azar de sobra.
// ----------------------------------------------------------------------
function salaNueva() {
  const az = crypto.getRandomValues(new Uint8Array(12));
  return 'omi-' + [...az].map(b => b.toString(36).padStart(2, '0')).join('').slice(0, 20);
}

export async function convoca(estado, titulo, cuando, nota) {
  const d = {
    titulo: titulo.trim(),
    cuando: F.Timestamp.fromDate(cuando),
    sala: salaNueva(),
    convoca: estado,
    creado: F.serverTimestamp(),
  };
  const n = (nota || '').trim();
  if (n) d.nota = n;
  const ref = await F.addDoc(F.collection(db, 'reuniones'), d);
  return ref.id;
}

// Las que aún no han pasado, de todas las delegaciones, en orden.
export async function leeReuniones() {
  const desde = new Date(Date.now() - 2 * 60 * 60 * 1000);   // dos horas de cortesía
  const q = F.query(
    F.collection(db, 'reuniones'),
    F.where('cuando', '>=', F.Timestamp.fromDate(desde)),
    F.orderBy('cuando'),
    F.limit(50),
  );
  const r = await F.getDocs(q);
  const lista = [];
  r.forEach(d => {
    const v = d.data() || {};
    lista.push({
      id: d.id,
      titulo: v.titulo || '',
      cuando: v.cuando && v.cuando.toDate ? v.cuando.toDate() : null,
      sala: v.sala || '',
      convoca: v.convoca || '',
      nota: v.nota || '',
    });
  });
  return lista;
}

export async function retiraReunion(id) {
  await F.deleteDoc(F.doc(db, 'reuniones', id));
}
