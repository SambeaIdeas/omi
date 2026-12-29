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
`sambeaideas.github.io`. Sin esto el acceso no funcionará desde el portal.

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

## 7. Dar de alta cada delegación

Dos cosas por estado.

**a) La cuenta.** En **Authentication › Users › Añadir usuario**, con el correo
de la delegación.

No pongas tú la contraseña definitiva. Pulsa después **⋮ › Restablecer
contraseña** y Firebase le manda un enlace para que la ponga quien va a usarla.
Así no pasa por Discord ni la ves tú nunca.

**b) Qué estado representa.** En **Firestore › Iniciar colección**:

- colección `usuarios`
- ID del documento: el **UID** del usuario, que sale en Authentication
- un campo `estado`, de tipo `string`, con **el nombre corto exacto** del estado
  tal como aparece en el portal: `Antiska`, `La Cuadricueva`, `Unión Carpetana`…

El nombre tiene que coincidir carácter por carácter, tildes incluidas. Si no
coincide, esa delegación entrará pero verá «tu cuenta no está asociada a ningún
estado».

**Esta colección no se puede escribir desde ninguna página web**, ni siquiera
siendo administrador. Solo desde la consola. Es el cerrojo del sistema: si se
pudiera tocar desde el navegador, cualquiera se asignaría el estado que quisiera.

---

## Cómo queda funcionando

1. La delegación entra en **Acceso de delegados** y guarda su ficha.
2. Lo guardado va a Firestore, no al portal: el portal no cambia todavía.
3. El viernes a las 8:00 UTC, el flujo recoge todo lo de la semana y **abre una
   pull request** con el resumen de cambios.
4. La Secretaría la mira y la fusiona. Al fusionarla, el sitio se vuelve a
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
