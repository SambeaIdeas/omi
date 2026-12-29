# Portal de la Organización de Micronaciones Ibéricas

Sitio estático de la OMI: 27 páginas generadas por un script, sin dependencias.
Se publica solo en GitHub Pages cada vez que cambia `main`.

## Cómo está montado

| archivo | qué es |
|---|---|
| `_construir.py` | genera las 27 páginas. **Toda edición compartida se hace aquí** |
| `_comprobar.py` | comprueba enlaces, HTML y que los escaños cuadren |
| `_importar.py` | mete en el sitio las fichas que mandan las delegaciones |
| `datos/delegaciones.json` | lo que ha enviado cada delegación. **Manda sobre todo lo demás** |
| `css/site.css` | hoja de estilo única |
| `assets/banderas/` | banderas en WebP |

```bash
python3 _construir.py     # regenerar las páginas
python3 _comprobar.py     # comprobar que no hay nada roto
```

Las páginas HTML están en el repositorio ya generadas, así que se pueden leer sin
ejecutar nada. No se editan a mano: el siguiente `_construir.py` las sobrescribe.

## Si representas a un estado miembro

Abre el [formulario de ficha](../../issues/new?template=ficha.yml) con los datos de tu
estado. Rellena solo lo que quieras cambiar: **los campos vacíos no borran nada**.

Lo que manda una delegación sobre su propio estado tiene prioridad sobre lo que figure
en el sitio o en la microwiki, que está desactualizada.

Dos excepciones: la **fecha de ingreso** la fija el Parlamento al admitir al estado, no
la delegación; y los datos que afectan a la organización entera (fundación, mandatos,
admisiones acordadas en sesión) se deciden en sesión.

## Cómo se aprueba una ficha

1. Llega la incidencia y un flujo automático comenta **qué cambiaría**. No publica nada.
2. La Secretaría comprueba que quien escribe representa a ese estado.
3. Al poner la etiqueta `aprobado` —que solo puede poner quien tenga permisos— se
   aplica, se registra el cambio y el sitio se vuelve a publicar solo.

## Banderas

Las banderas de los estados proceden de la microwiki de la OMI, bajo CC BY-SA, o las ha
facilitado la propia delegación.

## Dónde está publicado

| dirección | cómo se actualiza |
|---|---|
| https://omi-iberia.netlify.app | despliegue manual, por ahora |
| https://sambeaideas.github.io/omi/ | sola, en cada push a `main` |

Las dos sirven el mismo `dist/`, que arma `_reunir.sh`. Mientras Netlify no esté
conectado al repositorio, **puede quedarse atrás**: lo que se publique en GitHub
Pages no aparece allí hasta que se despliegue a mano.
