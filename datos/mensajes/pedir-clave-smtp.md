# Mensaje para el dueño del correo de la OMI

Para César o Alejandro I de Arramendi, **por privado**, no por el canal: lo que
se pide es una credencial.

---

**Una cosa técnica del portal, y necesito tu mano porque la cuenta es tuya**

El portal ya tiene el sistema de cuentas montado: cada delegación podrá
mantener la ficha de su estado. Hay un problema y lo he localizado.

Los correos de confirmación que manda Firebase **no están llegando a ninguna
parte**. No es spam: no salen. La configuración está bien y el buzón de la OMI
recibe de sobra, pero Firebase parece tener el proyecto restringido. Sin esos
correos nadie puede terminar de registrarse, ni yo.

La solución es que los mande Google desde `omi.parlamento@gmail.com` en vez de
mandarlos Firebase. Para eso hace falta una **contraseña de aplicación** de esa
cuenta, y como no la administro yo, te lo pido a ti.

Son dos pasos:

1. En `myaccount.google.com/security`, activa la **verificación en dos pasos**
   si no la tiene ya.
2. En `myaccount.google.com/apppasswords`, crea una y ponle de nombre «Portal
   OMI». Te dará 16 letras.

Mándame esas 16 letras por privado y las pego en la configuración.

**Qué es exactamente lo que me das**, para que lo sepas antes:

- **No es la contraseña de la cuenta.** No da acceso al buzón, ni a leer los
  correos, ni a entrar en la cuenta de Google.
- Sirve **solo para enviar correo** desde esa dirección.
- **La revocas cuando quieras** desde esa misma página, y deja de funcionar al
  momento.
- Si algún día cambias la contraseña de la cuenta, Google la revoca sola. Si
  pasa, el portal dejará de mandar correos y habrá que generar otra: avísame y
  lo arreglamos.

Si prefieres no soltarla, la alternativa es comprar un dominio para la OMI
—unos 10-15 € al año— y montarlo con un servicio de correo propio, que además
quitaría el `firebaseapp.com` de los enlaces. Dijiste que a futuro se podría; si
lo veis ahora, lo hacemos así y nadie comparte nada.

---

## Para mí, cuando llegue
Pegar las 16 letras en Authentication → Plantillas → Configuración del SMTP, en
el campo de contraseña, que ya está todo lo demás relleno. Después probar en
`entrada.html`.
