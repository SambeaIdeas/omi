# Seguimiento de las microwikis

Parte automático. Cada medianoche se leen la microwiki de la OMI, las de sus estados
miembros, candidatos, observadores y asociados, y las páginas relacionadas, y aquí se
anota **lo que no cuadra con el portal**.

Dos cosas que este archivo no es:

- **No es una lista de correcciones pendientes.** La norma del proyecto es que lo que
  manda una delegación pesa más que la microwiki, que además se contradice a sí misma
  con frecuencia. Un hallazgo marcado con ⚠ choca con un dato enviado por una
  delegación: ahí gana la delegación salvo que el usuario diga lo contrario.
- **No se aplica solo.** Altas, bajas, fechas de ingreso, diputados y cargos los decide
  el usuario. La tarea de los viernes publica el portal, no cambia su contenido.

Entradas nuevas arriba.

---

## 2027-01-02

- **Lectura no realizada**: la microwiki no respondió (tiempo de conexión agotado en todos los intentos, entre las 16:06 y las 16:08), así que no se leyó ninguna página. **No equivale a «sin novedad»**: no se sabe si algo ha cambiado desde el 30-12-2026. Página de partida: `https://es.micronations.wiki/wiki/Organización_de_Micronaciones_Ibéricas`. El resto de sitios probados sí respondía. Queda pendiente para la próxima lectura.

## 2026-12-30

Segunda lectura. Solo va lo nuevo o lo que ha cambiado; lo demás de la entrada del 29 sigue igual.

**Ha cambiado**

- **Antiska — condición**: el infobox de la OMI ya no la cuenta entre los miembros y la pone como candidata, igual que su tabla; el infobox baja así de 15 a 14 miembros. La página del Parlamento (2 diputados) y la de Antiska siguen tratándola como miembro / el portal dice candidata y 0 diputados, según la delegación / no tocar: la microwiki se acerca al portal.
- **Árax — ya hay página legible**: el 29 constaba como 404, pero existe con otro título (`https://es.micronations.wiki/wiki/República_Democrática_de_Árax`). Dice «República Democrática de Árax», capital Lux, español, presidente Francisco Martínez / el portal deja capital y territorio en blanco, con «Áraxino» como lengua y la nota de que la delegación no ha mandado datos / recomiendo completar nombre y capital citando la microwiki, o pedirlos a la delegación.
- **Fuertonia — ya hay página legible**: existe como `https://es.micronations.wiki/wiki/República_de_Fuertonia`. La microwiki se contradice en la capital: Nuevo Alberche en el infobox y El Fuerte en el texto / el portal dice Nuevo Alberche / no tocar; preguntar.

**No anotado antes**

- **La Cuadricueva — diputados y jefatura** ⚠: la microwiki deja vacía la casilla de diputados y dice que no hay jefe de Estado, con Kantauri como portavoz de la Asamblea / el portal dice 2 diputados y «Presidente Kantauri», según la delegación / gana la delegación.
- **Gaztaño — lenguas**: su página añade gallego y valenciano como cooficiales; la tabla de la OMI solo da español y euskera / el portal dice español y euskara / preguntar a la delegación.
- **Reino Templario — territorio**: la tabla de la OMI le da también Tarragona, Mallorca, Formentera, Navarra, Burgos, Toledo y Santarém (Portugal) / el portal dice solo Castellón / recomiendo completarlo.
- **Arjaña — jefatura**: la microwiki da al rey Daniel I, a Marcos Postigo como presidente y a Orlando Miguel Hernández como vicepresidente desde el 29-11-2026 / la ficha del portal no recoge jefe de Estado / pedir confirmación a la delegación.
- **Doán — protectorado**: su página dice que se anexionó el Estado Soberano de Garal como protectorado el 07-07-2026 / el portal no lo recoge / contenido posible.
- **OMI — páginas de cargos, la microwiki se contradice**: el infobox de la Vicepresidencia mantiene a Marcos Postigo, mientras su propia tabla da a César Sacristán desde el 05-10-2026 / el portal dice César Sacristán / no tocar.

**Límites de la lectura**

- La Casa, Urilandia y Santo Granate siguen sin página enlazada desde la de la OMI: de ellas solo se leyó su fila en la tabla.
- Rechazada (403): `https://es.micronations.wiki/wiki/Especial:CambiosRecientes`. Sin ella no hay lista de ediciones: los cambios salen de comparar con la entrada del 29.
- No existe (404): `https://es.micronations.wiki/wiki/Vall-Sereny`.
- El final de las páginas de la OMI y de Zavidia volvió a llegar resumido, no literal. Las banderas no se compararon imagen a imagen.
- No se abrieron las páginas de los partidos nacionales, las de partidos menores de la OMI ni las de cada elección.

## 2026-12-29

Primera lectura completa. «Microwiki» es lo que dicen sus páginas; «portal», `_construir.py` y `datos/delegaciones.json`.

**Organización y cargos**

- **OMI — fecha del relevo de cargos**: las páginas de la Vicepresidencia y de la Secretaría dicen que César Sacristán y Alejandro I de Arramendi entraron el 05-10-2026, y que ese día cesaron Marcos Postigo y Miguel Soriano / el portal dice «fecha por confirmar» / recomiendo confirmarla y ponerla. Para la Presidencia no hay fecha fiable: véase la línea siguiente.
- **OMI — Presidencia, la microwiki se contradice**: el infobox de la OMI y el Parlamento dan a Miguel Soriano; la historia de la OMI y la página «Presidente de la OMI» (sin editar desde el 20-08-2026) mantienen a César Sacristán «hasta el presente» / el portal dice Miguel Soriano / no tocar.
- **OMI — crónica del 8 de diciembre**: si el relevo fue el 05-10-2026, no cuadra que el portal presente a César Sacristán el 08-12-2026 haciendo balance de su segundo mandato como presidente / revisar esa noticia al confirmar la fecha.
- **Arjaña — inicio de la Vicepresidencia de Marcos Postigo**: la microwiki dice 02-08-2026 / el portal dice 01-08-2026 / comprobar.
- **OMI — crisis de julio de 2026**: la microwiki tiene página propia de un «golpe de Estado» el 29-07-2026, que acabó con la dimisión de Alejandro de Arramendi como vicepresidente / el portal recoge el cese en esa fecha, pero no el motivo / decidir si va en Historia.
- **OMI — número de miembros, la microwiki se contradice**: el infobox dice 15 (con Antiska y Punto Aural; sin Ikerlàndia, La Casa, Santo Granate, Sambea ni Urilandia) y la tabla lista 18 / el portal dice los mismos 18 de la tabla / no tocar. Aparte, el lateral de Parlamento del portal aún pone «Delegaciones: 17».

**Parlamento y partidos**

- **Parlamento — escaños, la microwiki se contradice**: su página del Parlamento da 23 en el infobox y 25 en la lista de diputados; esa lista incluye a Antiska (2) y Punto Aural (1), y no a Sambea, Ikerlàndia ni Santo Granate / el portal suma 28 / no tocar.
- **Gaztaño, Zavidia y La Casa — diputados**: la lista de diputados da 1, 3 y 1; la tabla de miembros de la OMI, 2, 2 y 2 / el portal dice 2, 2 y 1 / confirmar con la Secretaría.
- **Unión Carpetana — diputados** ⚠: la página del Parlamento da a Dante Mastrangelo como tercer diputado y a Arean Ahmad como miembro antiguo desde el 18-10-2026; la página de la propia Unión sigue citando a Ahmad / el portal dice Soriano, Tatomir y Ahmad, según la delegación (23-12-2026) / gana la delegación; conviene preguntarle.
- **Partido Realista**: la microwiki lo da por fundado el 03-08-2026, como partido de gobierno, con 13 o 14 escaños de 25 según la página / el portal no lo menciona / recomiendo añadirlo.
- **Partidos disueltos**: la microwiki da por disueltos Nuevo Camino y Pacto Ibérico (03-08-2026), Partido de la Izquierda (31-07-2026) e Iberia Vnita (30-07-2025) / el portal los lista sin decirlo, con Nuevo Camino como «coalición de gobierno» y Pacto Ibérico como «grupo de la Secretaría actual» / recomiendo actualizar la lista.
- **Partido Unificado — disolución, la microwiki se contradice**: 06-12-2026 en la página de la OMI; 06-01 o 31-01-2026 en la del partido / el portal dice «disuelto», sin fecha / no tocar.

**Miembros**

- **Cilsur — forma de gobierno**: la microwiki dice que el 25-12-2026 se constituyó la Federación, con César Sacristán como emperador; la página antigua de la República Federal sigue publicada con otra jefatura / el portal ya usa «Federación de Cilsur», pero sin jefe de Estado ni gobierno / pedir el dato a la delegación.
- **Cilsur — lenguas y territorio** ⚠: la microwiki incluye territorio en Bulgaria y no cita el japonés / el portal, según la delegación, incluye el japonés y no Bulgaria / gana la delegación.
- **La Vall — fecha de ingreso** ⚠: la microwiki dice 11-08-2026 / el portal dice 10-08-2026, según la delegación / las fechas las fija el Parlamento: comprobar en acta.
- **La Vall — capital** ⚠: la microwiki la deja vacía y sitúa el reino en Jarafuel (Valencia) / el portal dice Anguilaria, Losas y Solana, según la delegación / gana la delegación.
- **Guadalhorce — jefatura**: la microwiki da como presidente a Eiden I de La Vall, y como vicepresidente y diputado en la OMI a David Ruiz / el portal no recoge ninguno / pedir confirmación a la delegación.
- **Sambea — fecha de ingreso, la microwiki se contradice**: su página dice 16-10-2026 y la tabla de la OMI 17-10-2026 / el portal dice 17-10-2026 / no tocar.
- **Pilatia — ingreso y lenguas**: su página dice «Reino de Pilatia», ingreso el 07-07-2025 y francés, árabe y español; la tabla de la OMI, 06-07-2025 / el portal dice «Pilatia», 06-07-2025 y árabe, francés y catalán / comprobar nombre y lenguas.
- **Valoria — nombre y capital**: su página dice «Reino de Valoria», capital Montemor, con reclamación simbólica también en Brasil / el portal dice «Valoria», sin capital y solo Portugal / recomiendo completarlo.
- **Zavidia — capital**: su página dice Zavidia y prevé territorio en Surinam / el portal no da capital y sitúa el estado en la Comunidad de Madrid, igual que la tabla de la OMI / recomiendo preguntar.
- **Santander — nombre oficial**: su página dice «Serenísimo Reino de Santander» / el portal dice «Santander» / recomiendo completarlo.
- **Reino Templario — nombre y lenguas**: su página se titula «Reyno Unido Sagrado de Beaulosagñe y los Caballeros Templarios del Santo Grial» y da seis lenguas / el portal dice «Reino Templario» y solo español / preguntar qué nombre prefieren.
- **Ikerlàndia — territorio**: su página dice Sabadell y un enclave en Deltebre (Tarragona) / el portal dice solo Barcelona / recomiendo añadir Tarragona.

**Candidatos**

- **Antiska — condición y diputados** ⚠: la microwiki la da como miembro en su propia página, en el infobox de la OMI y en el Parlamento (2 diputados), pero como candidata en la tabla de la OMI / el portal dice candidata y 0 diputados, según la delegación / no tocar.
- **Antiska — territorio** ⚠: su página incluye Anzoátegui (Venezuela) y no se vio en ella Las Palmas / el portal dice A Coruña, Castellón, Huelva y Las Palmas, según la delegación / gana la delegación.
- **Punto Aural — condición, la microwiki se contradice**: su página y el infobox de la OMI la dan como miembro; la tabla de candidatos, dentro de los Estados Unidos de Iberia / el portal dice lo mismo que la tabla / no tocar.
- **Inspinardo — nombre y calendario**: la microwiki dice ahora «Reino de Inspinardo», con rey Víctor I, territorio también en Torrevieja (Alicante) y Madrid, y adhesión plena prevista para el 04-02-2027 / el portal dice «Rep. Democrática de Inspinardo», solo Murcia / recomiendo actualizar el nombre y vigilar la fecha.
- **Ideal — bandera**: su página muestra bandera / el portal pone «Sin bandera publicada» / recomiendo añadirla. No copiar el campo de moneda: enlaza a un término racista.

**Proyectos**

- **Universidad Ibérica — fundación**: la microwiki se contradice: 02-11-2025 en su página, y dentro de la presidencia iniciada el 26-10-2025 en la de la OMI / el portal la pone en el hito del 26-10-2025 / recomiendo precisar la fecha.
- **Iberovisión**: la microwiki da a Cilsur como ganador en Alcalá (verano de 2026) y anuncia La Vall (invierno de 2026), sin resultados / el portal solo cita el concurso / contenido posible.

**Límites de la lectura**

- No existen (404): `https://es.micronations.wiki/wiki/La_Casa`, `https://es.micronations.wiki/wiki/Urilandia`, `https://es.micronations.wiki/wiki/Santo_Granate`, `https://es.micronations.wiki/wiki/Árax`, `https://es.micronations.wiki/wiki/Fuertonia`. Son las direcciones probadas; puede haber página con otro título.
- El final de `https://es.micronations.wiki/wiki/Organización_de_Micronaciones_Ibéricas` y de `https://es.micronations.wiki/wiki/Reino_de_Zavidia` solo se obtuvo resumido, no literal. La versión en wikitexto de la primera fue rechazada (403).
- Las banderas no se compararon imagen a imagen: un cambio de diseño pudo pasar inadvertido.
- No se leyeron las páginas de cada elección, ni las personales, ni las de Alcalá y Rascafría.

## 2026-12-29

- **Arranque.** Lectura nocturna puesta en marcha. El estado del portal a esta fecha:
  18 miembros, 28 escaños, Presidencia de Miguel Soriano (Unión Carpetana),
  Vicepresidencia de César Sacristán (Cilsur) y Secretaría de Alejandro I de Arramendi
  (Gaztaño).
- **Discrepancias conocidas y no aplicadas a esta fecha**, por si reaparecen en el parte:
  - La Casa — diputados: la microwiki dice 2, el portal dice 1.
  - Vall-Sereny: sigue como candidata en la microwiki; el usuario la dio por disuelta. ⚠
  - La microwiki da presidentes distintos en su infobox y en su sección de historia.
  - Fechas del relevo de cargos: sin publicar. En el portal figuran como
    «fecha por confirmar».
