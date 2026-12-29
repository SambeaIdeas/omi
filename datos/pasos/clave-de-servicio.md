# Automatizar la recogida de los viernes

Hoy el flujo «Actualización de los viernes» se ejecuta, comprueba si existe el
secreto `FIREBASE_SERVICE_ACCOUNT`, no lo encuentra y se salta el trabajo. No
falla; simplemente no recoge nada, y alguien tiene que pasar las fichas a mano.

Esto lo arregla. Son cinco minutos.

## Antes de empezar: qué es esta clave

Es un archivo JSON que abre la base de datos **entera** sin contraseña, sin
correo de confirmación y sin que valgan las reglas de seguridad. Las reglas
protegen a quien entra desde la web; esta clave entra por detrás.

Quien la tenga puede leer todas las fichas, todos los correos de las
delegaciones y borrar lo que quiera. Por eso:

- No la pegues en un chat, ni en Discord, ni me la pases a mí.
- No la metas en el repositorio. El `.gitignore` ya bloquea
  `*serviceAccount*.json` y `firebase-adminsdk*.json`, pero no te fíes del
  nombre del archivo.
- Bórrala del ordenador en cuanto esté guardada en GitHub.

Si algún día se escapa, se revoca desde la misma pantalla donde se crea.

## 1. Crear la clave

1. Entra en https://console.firebase.google.com/project/omi-cuentas/settings/serviceaccounts/adminsdk
2. Pulsa **Generar nueva clave privada** y confirma.
3. Se descarga un archivo con un nombre tipo `omi-cuentas-firebase-adminsdk-....json`.

## 2. Guardarla como secreto del repositorio

**Lo más limpio, desde la terminal** (así la clave no pasa por ninguna ventana
del navegador ni se queda en el portapapeles). Cambia la ruta por la del archivo
que se acaba de descargar:

    gh secret set FIREBASE_SERVICE_ACCOUNT --repo SambeaIdeas/omi < ~/Descargas/omi-cuentas-firebase-adminsdk-XXXX.json

**O por la web**, si lo prefieres:

1. https://github.com/SambeaIdeas/omi/settings/secrets/actions
2. **New repository secret**
3. Nombre, exactamente: `FIREBASE_SERVICE_ACCOUNT`
4. En el valor, el **contenido entero** del JSON: desde la primera llave hasta
   la última, sin quitar ni añadir nada.

## 3. Comprobar que funciona

Sin esperar al viernes:

    gh workflow run "Actualización de los viernes" --repo SambeaIdeas/omi

Un minuto después:

    gh run list --repo SambeaIdeas/omi --limit 3

Si sale `success` y en el registro no aparece «No hay secreto», está hecho.
Si ninguna delegación ha guardado nada nuevo, dirá «Ningún cambio esta semana»,
que también es señal de que funcionó.

## 4. Borrar el archivo descargado

    shred -u ~/Descargas/omi-cuentas-firebase-adminsdk-XXXX.json

El secreto ya vive en GitHub; el archivo del ordenador solo es un riesgo.

## Lo que esto NO arregla

La pull request de los viernes dice al final «Al fusionar, el sitio se vuelve a
publicar». **Eso hoy no es verdad**: Netlify no está conectado al repositorio de
GitHub, los despliegues se mandan a mano. Al fusionar, el cambio entra en `main`
y ahí se queda hasta que alguien publique.

Son dos arreglos distintos y conviene no confundirlos:

- **Este**, el secreto, hace que las fichas se recojan solas.
- **Conectar Netlify al repositorio** haría que fusionar publique.

El segundo consume créditos de Netlify en cada publicación, así que merece
decidirse aparte y mirando el gasto.
