# Mensaje para el Discord: pedir el correo de cada delegación

**Listo para mandar** desde el 29-12-2026, cuando se comprobó que el correo de
confirmación llega de verdad.

Revisado contra lo que el portal hace de verdad. Se corrigieron tres cosas que
decía la primera versión y que no eran ciertas; quedan anotadas abajo.

---

**Cuentas del portal de la OMI**

El portal ya tiene cuentas. Cada estado miembro va a tener la suya, y con ella
podréis mantener **vosotros mismos** la ficha de vuestro estado en vez de
dictármela: nombre oficial, capital, territorio, lenguas, diputados, jefatura,
forma de gobierno, lema, fundación, moneda, habitantes, norma fundamental,
patrón, deporte y web. También da acceso a la sala de reuniones del Parlamento,
y desde ella **cada delegación puede convocar sus propias llamadas**: pones día
y hora y la ven las demás.

Lo que guardéis no sale publicado al momento: se recoge los viernes y la
Secretaría lo revisa antes de que entre en el portal. Ninguna delegación puede
ver ni tocar la ficha de otra. Yo sí veo todas, porque administro el servidor;
no os prometo lo contrario.

**Lo que necesito de cada uno: una dirección de correo**, la que queráis usar
para vuestra delegación. **Mandádmela por privado**, mejor que por el canal, que
es vuestro correo y no hace falta dejarlo a la vista de todos.

Con eso doy de alta vuestro estado. Después os registráis vosotros en
https://omi-iberia.netlify.app/registro.html eligiendo vuestro estado y poniendo
**una contraseña que elegís vosotros**: no la veo ni la guardo. Si se os olvida,
hay un «He olvidado la contraseña» en la pantalla de entrada.

Dos avisos:

- Al registraros os llega un correo de confirmación. Llega desde una dirección
  de Gmail, no desde un dominio de la OMI: es provisional, hasta que la
  organización tenga dominio propio. **Miradlo en Spam**, que es un remitente
  nuevo y los filtros están quisquillosos. Si aparece ahí, marcadlo como «no es
  spam» y los siguientes llegarán bien. Si no os llega en unos minutos,
  decídmelo en vez de reintentar.
- Mandadme el correo **tal y como se escribe**. Lo doy de alta exacto y si baila
  una letra no podréis registraros.

Si alguien prefiere no tener cuenta, decídmelo y le sigo manteniendo yo la ficha.

---

## Lo que se corrigió de la primera versión

1. **«Ni yo puedo entrar en la vuestra»** — era falso. Las reglas protegen a las
   delegaciones **unas de otras**, no de quien administra el servidor. Desde la
   consola de Firebase se ven y se editan todas las fichas, se puede cambiar el
   correo de cualquier invitación y se puede forzar el cambio de una contraseña.
   Prometer lo contrario a diecisiete personas es de las cosas que destrozan la
   confianza el día que alguien lo descubre.
2. **«sin pasar por mí»** — tampoco. La recogida de los viernes **abre una pull
   request**, no publica: la Secretaría revisa antes. Mejor decirlo, porque además
   tranquiliza.
3. **Pedir el correo por el canal** — ahora se pide por privado. Son direcciones
   personales.

## El aviso que llevaba, y por qué ya no
Este mensaje estuvo retenido porque prometía un correo de confirmación que nunca
habíamos visto llegar. Lanzarlo así habría dejado a diecisiete delegaciones con
cuentas a medias y a la Secretaría dando explicaciones.

El 29-12-2026 se montó el envío por SMTP y se comprobó el circuito entero de
punta a punta con la cuenta de Sambea: llegó el correo, se confirmó, se vinculó
la cuenta y se guardó la ficha. La condición está cumplida.

Queda una fragilidad que conviene no olvidar: el correo sale de la cuenta
personal del delegado de Sambea, no de una de la OMI. Si esa persona cambia su
contraseña de Google, el portal deja de mandar correos **sin avisar**. El arreglo
de verdad es un dominio propio.

## Lo que todavía es a mano
El mensaje dice que lo que guarden «se recoge los viernes y la Secretaría lo
revisa». Eso sigue siendo cierto, pero **hoy la recogida es manual**: el flujo
automático de los viernes está escrito y activo, y comprueba si existe el
secreto `FIREBASE_SERVICE_ACCOUNT`; como no existe, se salta el trabajo y avisa.
No falla, simplemente no recoge nada.

Mientras siga así, alguien tiene que mirar las fichas en
https://omi-iberia.netlify.app/secretaria.html y pasarlas al portal. Con pocas
delegaciones dadas de alta no es carga; con diecisiete sí lo será.

Para automatizarlo hace falta crear una clave de cuenta de servicio en la
consola de Firebase y guardarla como secreto del repositorio. Esa clave abre la
base de datos entera sin contraseña ni verificación, así que la descarga y la
pega el dueño del proyecto, no un agente.

## A quién pedírselo
Las 17 que no son Sambea, que ya tiene cuenta y ficha.

Las altas ya no hay que hacerlas desde la consola: se dan desde
https://omi-iberia.netlify.app/secretaria.html, que además enseña de un vistazo
quién tiene invitación, quién tiene cuenta y quién ha mandado ficha.

Cuidado con las cinco que llevan tilde o eñe, porque el nombre tiene que
coincidir exacto: **Arjaña, Doán, Gaztaño, Unión Carpetana, Ikerlàndia**.
