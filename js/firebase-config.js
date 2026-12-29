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
  apiKey:            "PENDIENTE",
  authDomain:        "PENDIENTE.firebaseapp.com",
  projectId:         "PENDIENTE",
  storageBucket:     "PENDIENTE.firebasestorage.app",
  messagingSenderId: "PENDIENTE",
  appId:             "PENDIENTE"
};

export const SIN_CONFIGURAR = CONFIG.projectId === "PENDIENTE";
