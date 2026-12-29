# OMI-Cuentas · puesta en marcha

Una cuenta por estado miembro. Cada delegación entra, completa su ficha y
**no puede ver ni tocar la de nadie más**.

El código ya está escrito y publicado. Falta lo que solo puedes hacer tú,
porque hace falta tu cuenta de Google. Son unos veinte minutos.

---

## Lo primero: dónde está la seguridad

Esto importa más que los pasos, así que va antes.

**El archivo `js/firebase-config.js` es público y no pasa nada.** Lleva una
`apiKey` a la vista en el repositorio. No es una contraseña: Firebase la enseña
en todas las webs que lo usan. Solo dice *a qué proyecto hablar*, no da permiso
para nada. Si alguien la copia, no consigue absolutamente nada.

**Lo que de verdad protege es `firestore.rules`**, que las aplica el servidor de
Firebase. Aunque alguien reescriba entera la página en su navegador —y puede
hacerlo—, el servidor sigue diciendo que no. Las reglas impiden:

- entrar sin haber confirmado el correo
- leer o escribir la ficha de otro estado
- cambiar quién representa a quién, desde cualquier página
- inventarse campos, falsear la fecha o borrar una ficha

**La única clave de verdad** es la de la cuenta de servicio del paso 6. Esa sí es
secreta, va en los secretos del repositorio y no debe escribirse en ningún
archivo del proyecto.

---

## 1. Crear el proyecto

En <https://console.firebase.google.com> › **Añadir proyecto**. Llámalo `omi` o
lo que prefieras. Google Analytics no hace falta.

## 2. Activar la entrada por contraseña

**Compilación › Authentication › Comenzar › Correo electrónico/contraseña**.
Actívalo. El enlace mágico por correo no hace falta.

En **Authentication › Settings › Dominios autorizados**, añade
`omi-iberia.netlify.app`. Sin esto el acceso no
funcionará desde el portal: Firebase rechaza la petición por dominio no autorizado.

**Cada dirección nueva del portal hay que añadirla aquí.** Es el paso que se olvida
cuando se cambia de alojamiento, y el síntoma es que las cuentas dejan de funcionar
de golpe sin que nadie haya tocado el código.

## 3. Crear la base de datos

**Compilación › Firestore Database › Crear base de datos**, en **modo
producción** (no en modo de prueba, que deja entrar a cualquiera durante 30 días).
Región: `eur3` o `europe-west1`.

## 4. Subir las reglas

Pega el contenido de `firestore.rules` en **Firestore › Reglas** y publica.
Sin este paso no hay seguridad ninguna.

## 5. Pegar la configuración

**Configuración del proyecto › Tus apps › `</>` App web**. Registra la app y
copia el objeto `firebaseConfig`.

Pega esos valores en `js/firebase-config.js`, sustituyendo los `PENDIENTE`.
Son públicos: pueden ir al repositorio sin problema.

## 6. La cuenta de servicio, para la recogida de los viernes

**Configuración del proyecto › Cuentas de servicio › Generar nueva clave
privada**. Descarga el JSON.

En GitHub: **Settings › Secrets and variables › Actions › New repository
secret**, con el nombre exacto `FIREBASE_SERVICE_ACCOUNT` y el contenido entero
del JSON.

> **Este archivo sí es una llave maestra.** Da acceso completo al proyecto,
> saltándose las reglas. No lo pegues en Discord, no lo subas al repositorio y
> bórralo del ordenador cuando lo hayas puesto en el secreto.

Mientras no exista ese secreto, el flujo de los viernes se salta la recogida sin
dar error.

## 7. Autorizar a cada delegación

Las delegaciones **se dan de alta solas** en `registro.html`: eligen su estado,
ponen su correo y su contraseña, y reciben un correo de confirmación.

Lo único que haces tú es decir **qué correo puede reclamar cada estado**. Sin eso,
quien se registre crea una cuenta que no da acceso a ninguna ficha.

En **Firestore › Iniciar colección**:

- colección `invitaciones`
- un documento por estado, con **el nombre corto exacto** como ID del documento:
  `Antiska`, `La Cuadricueva`, `Unión Carpetana`… tildes incluidas
- un único campo `correo`, de tipo `string`, con el correo de esa delegación

Ejemplo: documento `Antiska`, campo `correo` = `delegacion@antiska.example`.

Cuando esa delegación se registre con ese correo y elija Antiska, la cuenta queda
vinculada sola. Si usa otro correo, la cuenta se crea pero sin acceso, y la
página se lo dice.

**Por qué así.** Elegir el estado en un desplegable no puede dar permiso: si
bastara con eso, cualquiera entraría como Antiska y la confirmación por correo
solo probaría que controla *su* correo. La lista de `invitaciones` es lo que
convierte la solicitud en permiso, y **no se puede leer ni escribir desde
ninguna página web**: ni listar los correos de las delegaciones, ni añadirse uno.
Solo desde la consola.

Una vez vinculada, **la cuenta no puede cambiar de estado desde la web**. Si una
delegación cambia de manos, lo arreglas tú en la consola.

## Cómo queda funcionando

1. La delegación se da de alta en **registro.html**, confirma su correo y
   entra. Queda vinculada sola si su correo estaba autorizado.
2. Guarda su ficha desde el panel.
3. Lo guardado va a Firestore, no al portal: el portal no cambia todavía.
4. El viernes a las 8:00 UTC, el flujo recoge todo lo de la semana y **abre una
   pull request** con el resumen de cambios.
5. La Secretaría la mira y la fusiona. Al fusionarla, el sitio se vuelve a
   publicar.

Nada entra en el portal sin que alguien lo apruebe, igual que con las fichas por
issue. Si algún viernes quieres recogerlo antes, puedes lanzar el flujo a mano
desde la pestaña **Actions**.

## Lo que cuesta

Nada, para este tamaño. El plan gratuito de Firebase da 50.000 lecturas y 20.000
escrituras al día. Diecisiete delegaciones editando su ficha de vez en cuando no
se acercan ni de lejos.

## Mientras tanto

Las dos páginas ya están publicadas y, sin configurar, avisan de que las cuentas
no están listas y no dejan escribir nada. No se rompe nada por publicarlas antes
de tiempo. El formulario abierto de `ficha.html` sigue funcionando igual.

## La sala de reuniones

La sala de `reuniones.html` **no** tiene su nombre en el portal. Está en Firestore,
en `config/reunion`, con dos campos de texto:

| campo | ejemplo | para qué |
|---|---|---|
| `sala` | `omi-parlamento-2b26bf…` | el nombre de la sala en el servidor de Jitsi |
| `dominio` | `meet.jit.si` | qué servidor se usa |

Solo lo leen las delegaciones registradas y con el correo confirmado; escribirlo,
únicamente desde la consola.

**Por qué no está en la página.** Las salas de Jitsi son públicas: quien sabe el
nombre, entra. Si estuviera en el HTML, cualquiera podría sentarse en una sesión del
Parlamento. Ponerle contraseña a la sala no arregla nada, porque habría que publicarla
en el mismo sitio.

**Para cambiar de sala** (por ejemplo tras una sesión delicada), edita `sala` y pon
otro nombre largo y aleatorio. No hace falta volver a publicar el portal.

**Para cambiar de servidor**, edita `dominio`. Sirve cualquier instancia de Jitsi.
Conviene saberlo: jitsi.org dice de su instancia pública que «no está pensada para
aplicaciones en producción», y ya la hemos visto caerse.

## La cuenta de redacción

Quien publica La Voz de Iberia necesita una cuenta con permiso de redacción. No es
una delegación: no representa a ningún estado y no tiene ficha que rellenar.

**La contraseña la pones tú y no la ve nadie más, yo incluido.** Por eso la cuenta se
crea en la consola y no por el portal.

### 1. Crear la cuenta
**Authentication › Users › Add user.** Correo y contraseña. Elige una contraseña larga
que no uses en ningún otro sitio: esta cuenta puede cambiar lo que lee todo el mundo en
el portal, así que es la más valiosa del sistema. Si alguna vez la escribes en un chat,
en un correo o en un documento, ha dejado de servir: cámbiala.

Copia el **UID** que aparece en la lista.

### 2. Confirmar el correo
Las reglas exigen el correo confirmado. Entra una vez en `entrada.html` con esa cuenta:
te mandará el enlace de confirmación.

### 3. Darle el permiso
En **Firestore**, colección `usuarios`, documento con **ese UID**:

| campo | tipo | valor |
|---|---|---|
| `correo` | string | el correo de la cuenta |
| `redaccion` | boolean | `true` |
| `firmado` | string | cómo aparece en la redacción, p. ej. `Secretaría de la OMI` |

Sin `estado`: no representa a ninguna micronación, así que no puede tocar la ficha de
ninguna.

**Esto solo se pone desde la consola.** El alta por la web admite únicamente `estado`,
`correo` y `alta`, así que **nadie puede nombrarse redactor a sí mismo**, y una cuenta
ya vinculada no puede modificarse desde el navegador.

### 4. Publicar
La página es **`redaccion.html`**. No está enlazada desde el portal a propósito: no
hace falta anunciar dónde se publica. Se escribe el número y sale **al guardarlo**, sin
esperar al viernes.

Si hay un número publicado, el formulario lo carga para corregirlo en vez de empezar de
cero.
