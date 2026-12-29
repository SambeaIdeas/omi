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
