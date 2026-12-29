// ----------------------------------------------------------------------
//  Configuración de Firebase para OMI-Cuentas.
//
//  ESTOS VALORES SON PÚBLICOS Y NO SON UNA CONTRASEÑA. Firebase los pone
//  a la vista en cualquier web que lo use; sirven para saber a qué
//  proyecto hablar, no para dar permiso. Quien los copie no consigue nada:
//  lo que decide qué puede hacer cada uno son firestore.rules, que las
//  aplica el servidor.
//
//  Cópialos de la consola de Firebase:
//    Configuración del proyecto › Tus apps › App web › Configuración del SDK
// ----------------------------------------------------------------------
export const CONFIG = {
  apiKey:            "AIzaSyAxCRMLnfl_twPZfDDAbS_PnGlnkcqIpJY",
  authDomain:        "omi-cuentas.firebaseapp.com",
  projectId:         "omi-cuentas",
  storageBucket:     "omi-cuentas.firebasestorage.app",
  messagingSenderId: "45044706211",
  appId:             "1:45044706211:web:209d19778677b49845c816"
};

export const SIN_CONFIGURAR = CONFIG.projectId === "PENDIENTE";
