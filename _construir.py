#!/usr/bin/env python3
"""Genera las páginas del portal de la OMI a partir de una plantilla común.
Editar el contenido aquí y ejecutar:  python3 _construir.py
Las páginas resultantes son HTML estático, sin dependencias."""
import html
import pathlib
import re
import unicodedata

DEFS = open('js/_defs.html', encoding='utf-8').read()

REPO_GITHUB = 'SambeaIdeas/omi'   # cambiar aquí si el repositorio se llama de otro modo

NAV = [('index.html','Portada'), ('la-omi.html','La OMI'), ('estados.html','Estados miembros'),
       ('parlamento.html','Parlamento'), ('cronica.html','Crónica'), ('voz.html','La Voz'), ('historia.html','Historia'),
       ('adhesion.html','Adhesión')]

# ---------------------------------------------------------------- datos
MIEMBROS = [
 # corto, oficial, capital, región, ingreso, diputados, idiomas, iniciales, color
 ('Arjaña','Arjaña','Ladera del Carmolí','Aragón · Huesca','26-10-2025','3','Español','AR','#7a1f2b'),
 ('Cilsur','República Federal de Cilsur','MC-Ciudad de Cilsur','Castilla y León · Segovia','25-01-2025','3','Español, búlgaro, galego','CI','#13507a'),
 ('Doán','Principado de Doán','La Torre de Doán','Aragón · Teruel','07-07-2026','1','Español','DO','#8a5a1f'),
 ('Gaztaño','Reino de Gaztaño','Gaztaño','País Vasco · Galicia · C. Valenciana','25-01-2025','2','Español, euskara','GA','#1f5e5a'),
 ('Guadalhorce','Guadalhorce','Guadalhorce','Andalucía · Málaga','03-09-2026','1','Guadalhorcense, español','GU','#9a6a12'),
 ('La Casa','La Casa','Madrid','Comunidad de Madrid','01-10-2026','1','Español','LC','#4a2a62'),
 ('La Cuadricueva','La Cuadricueva','Sin capital','País Vasco · Bizkaia','14-12-2026','2','Euskara, español','CU','#2a6342'),
 ('La Vall','Reino de La Vall y el Estado Libre del Llobregat','Anguilaria · Losas · Solana','C. Valenciana (Valencia y Alicante) · Barcelona · Comunidad de Madrid','10-08-2026','1','Castellano, valenciano','LV','#a04418'),
 ('Pilatia','Pilatia','Isla de Cabrera','Illes Balears','06-07-2025','1','Àrab, français, català','PI','#1a6e8c'),
 ('Sambea','Monarquía de Sambea','Sambeagrado','C. Valenciana · Valencia','17-10-2026','2','Español, esperanto','SA','#2d4a8a'),
 ('Santander','Santander','Santander','Cantabria','18-10-2025','1','Español, english, latín','ST','#1d3f66'),
 ('Reino Templario','Reino Templario','Peñíscola','C. Valenciana · Castellón','23-10-2025','1','Español','TP','#8c1a1a'),
 ('Unión Carpetana','Unión Carpetana','Plaza Chiloeches','Comunidad de Madrid','02-07-2025','3','Español','UC','#3a5a2a'),
 ('Valoria','Valoria','—','Portugal · Viseu','08-07-2026','2','Português','VA','#1f6b3a'),
 ('Zavidia','Reino de Zavidia','—','Comunidad de Madrid','01-08-2026','2','Nederlands, español','ZA','#5a3a1f'),
 ('Ikerlàndia','República de Ikerlàndia','La Guárina','Catalunya · Barcelona','31-10-2026','2','Español, ikerlandés','IK','#1f5f6b'),
 ('Urilandia','Urilandia','—','Comunidad de Madrid','24-10-2026','0','Español','UR','#6b3f7a'),
 ('Santo Granate','Santo Granate','—','C. Valenciana · Castellón','20-12-2026','2','—','SG','#7a1f35'),
]

import json

def e(t): return html.escape(str(t), quote=False)

def ancla(n):
    # Sin lista de acentos a mano: cualquiera que falte (à, ç, ü...) se colaba
    # en un id y rompia el enlace sin avisar.
    base = unicodedata.normalize('NFD', n.lower().replace(' ', '-'))
    base = ''.join(c for c in base if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9-]', '', base.replace('ç', 'c'))


# Estados fundadores -> fecha en que volvieron a entrar en la refundacion.
# Explicito a proposito: antes se deducia de la fecha de ingreso y cualquier
# correccion de esa fecha hacia desaparecer el distintivo sin avisar.
# ---- lo que manda cada delegación, por encima de la microwiki (norma 18-12-2026)
RUTA_DELEG = pathlib.Path(__file__).parent / 'datos' / 'delegaciones.json'
DELEGACIONES = {}
if RUTA_DELEG.exists():
    DELEGACIONES = {k: v for k, v in
                    json.loads(RUTA_DELEG.read_text(encoding='utf-8')).items()
                    if not k.startswith('_')}

# campos de la tupla MIEMBROS que una delegación puede sobrescribir
_CAMPOS_TUPLA = {'oficial': 1, 'capital': 2, 'region': 3,
                 'ingreso': 4, 'diputados': 5, 'lenguas': 6}

def _aplicar_delegaciones():
    """Sobrescribe MIEMBROS y DETALLE con lo enviado por cada delegación."""
    global MIEMBROS
    nuevos = []
    for m in MIEMBROS:
        d = DELEGACIONES.get(m[0])
        if d:
            m = list(m)
            for clave, idx in _CAMPOS_TUPLA.items():
                if d.get(clave):
                    m[idx] = d[clave]
            m = tuple(m)
        nuevos.append(m)
    MIEMBROS = nuevos
    for nombre, d in DELEGACIONES.items():
        ficha = DETALLE.setdefault(nombre, {})
        for clave, valor in d.items():
            if clave in _CAMPOS_TUPLA or clave == 'recibido' or not valor:
                continue
            ficha[clave] = valor
        ficha['fuente'] = 'la delegación'
        if d.get('recibido'):
            ficha['recibido'] = d['recibido']

# ======================================================= páginas de estado
# Lo que cada delegación ha ido mandando y no cabía en la ficha resumida.
DETALLE = {
 'Antiska': dict(
     jefe='Emperador Ricardo I', gobierno='Monarquía absoluta',
     lema='Solo por encima del Emperador está Dios',
     moneda='Euro', fundacion='1 de febrero de 2025, a las 21:40', habitantes='33',
     ensenas=[('antiska','Bandera nacional, de paz'),
              ('antiska-guerra','Bandera de guerra'),
              ('antiska-civil','Bandera civil'),
              ('antiska-escudo','Escudo de armas')],
     fuente='la delegación'),
 'Sambea': dict(
     gobierno='Monarquía con Consejo de Ministros', lema='Processus Confidunt',
     moneda='Sambos', norma='Fueros de Sambea',
     territorios='Lucastan, Comodela, Valgraŝ, Novaria y Amelêtl',
     patrona='Santa Teresa de Lisieux', deporte='Kres Encliving',
     web='https://sambea.netlify.app', fuente='la delegación'),
 'Cilsur': dict(
     moneda='Euro', fundacion='7 de octubre de 2022', habitantes='51',
     cargo='Aporta la Vicepresidencia de la OMI: <strong>César Sacristán</strong>, vicepresidente, tras dos mandatos como presidente.',
     fuente='la microwiki'),
 'Gaztaño': dict(
     jefe='Rey Alejandro I de Arramendi',
     cargo='Aporta la Secretaría del Parlamento: <strong>Alejandro I de Arramendi</strong>.',
     fuente='la delegación'),
 'Unión Carpetana': dict(
     cargo='Aporta la Presidencia de la OMI: <strong>Miguel Soriano</strong>, presidente.',
     fuente='la delegación'),
 'La Vall': dict(diputado='Eiden I de La Vall', fuente='la delegación'),
 'Arjaña': dict(
     cargo='Aportó la Vicepresidencia de la OMI con <strong>Marcos Postigo Sánchez</strong>, vicepresidente desde el 1 de agosto de 2026 hasta la última renovación de cargos.',
     fuente='la microwiki'),
 'La Cuadricueva': dict(jefe='Presidente Kantauri', fuente='la delegación'),
}

LETRAS = {15:'quince', 16:'dieciséis', 17:'diecisiete', 18:'dieciocho', 19:'diecinueve',
          20:'veinte', 21:'veintiún', 22:'veintidós', 23:'veintitrés', 24:'veinticuatro',
          25:'veinticinco', 26:'veintiséis', 27:'veintisiete', 28:'veintiocho',
          29:'veintinueve', 30:'treinta'}

def en_letra(n):
    # Los recuentos escritos a mano se quedaban viejos cada vez que entraba o
    # salia un estado. Van tres veces. Ahora salen de len(MIEMBROS).
    return LETRAS.get(n, str(n))

_aplicar_delegaciones()
CUANTOS = en_letra(len(MIEMBROS))

# Lo de arriba corre ANTES de construir nada: si se mueve más abajo,
# las páginas ya compuestas se quedan con los datos viejos de la microwiki.

FUNDADORES = {'Cilsur': '02-07-2025', 'Gaztaño': '02-07-2025'}

BANDERAS = {
    'Antiska':'antiska', 'Arjaña':'arjana', 'Cilsur':'cilsur', 'La Cuadricueva':'cuadricueva',
    'Doán':'doan', 'Gaztaño':'gaztano', 'Guadalhorce':'guadalhorce', 'La Vall':'lavall',
    'Pilatia':'pilatia', 'Punto Aural':'puntoaural', 'Sambea':'sambea', 'Santander':'santander',
    'Reino Templario':'templario', 'Unión Carpetana':'carpetana', 'Valoria':'valoria',
    'Zavidia':'zavidia', 'La Casa':'lacasa',
    'Ikerlàndia':'ikerlandia', 'Urilandia':'urilandia', 'Santo Granate':'santo-granate',
}

def escudo(ini, color, cls='escudo', nombre=None, ruta='assets/banderas'):
    # Bandera real del estado; si no la hay, un recuadro con sus iniciales.
    archivo = BANDERAS.get(nombre)
    if archivo:
        return (f'<img class="bandera" src="{ruta}/{archivo}.webp" width="76" height="51" '
                f'loading="lazy" decoding="async" alt="Bandera de {e(nombre)}">')
    return f'<span class="bandera sin" style="background:{color}">{e(ini)}</span>'

def shell(archivo, titulo, desc, cuerpo, portada=False, activo=None):
    def item(h, t):
        cls = ' class="on"' if h == (activo or archivo) else ''
        return '<a href="' + h + '"' + cls + '>' + e(t) + '</a>'
    nav = '\n    '.join(item(h, t) for h, t in NAV)
    mast = ('' if portada else ' compacta')
    cabecera = (f'''<div class="wrap">
    <svg class="crest em-oro" viewBox="0 0 200 200"><use href="#umi-emblema"/></svg>
    <h1>Organización de Micronaciones Ibéricas</h1>
    <p class="motto">Una península, muchas banderas</p>
    <p class="est">Fundada el XXV de enero de MMXXV · Sede en MC-Ciudad de Cilsur</p>
  </div>''' if portada else f'''<div class="wrap">
    <a href="index.html" style="display:flex;align-items:center;gap:16px;color:inherit">
      <svg class="crest em-oro" viewBox="0 0 200 200"><use href="#umi-emblema"/></svg>
      <span><h1>Organización de Micronaciones Ibéricas</h1>
      <p class="est">Portal oficial · {len(MIEMBROS)} estados miembros</p></span>
    </a>
  </div>''')
    return f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<link rel="icon" href="assets/emblema.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="css/site.css">
</head>
<body>
{DEFS}
<div class="ribbon">
  <div class="wrap">
    <a href="voz.html">La Voz de Iberia</a>
    <a href="parlamento.html#actas">Actas del Parlamento</a>
    <a href="cronica.html">Prensa</a>
    <span class="sp"></span>
    <div class="langs"><a href="#" class="on">ES</a><a href="#">PT</a><a href="#">CA</a><a href="#">GL</a><a href="#">EU</a></div>
    <a href="reuniones.html">Reuniones</a> <a href="entrada.html">Acceso de delegados</a>
  </div>
</div>

<header class="masthead{mast}">
  {cabecera}
</header>

<nav class="bar" aria-label="Navegación principal">
  <div class="wrap">
    {nav}
  </div>
</nav>

{cuerpo}

<footer>
  <div class="wrap">
    <div class="fgrid">
      <div>
        <div class="fbrand">
          <svg width="56" height="56" viewBox="0 0 200 200" class="em-oro" style="flex-shrink:0"><use href="#umi-emblema"/></svg>
          <b>Organización de Micronaciones<br>Ibéricas</b>
        </div>
        <p>Organización intermicronacional de los estados ibéricos no simulacionistas de la península y sus islas adyacentes. Fundada en 2025.</p>
      </div>
      <div><h4>La OMI</h4><ul>
        <li><a href="la-omi.html">Qué es la OMI</a></li>
        <li><a href="la-omi.html#simbolos">Símbolos y heráldica</a></li>
        <li><a href="la-omi.html#lenguas">Régimen lingüístico</a></li>
        <li><a href="historia.html">Historia</a></li></ul></div>
      <div><h4>Instituciones</h4><ul>
        <li><a href="parlamento.html">Parlamento</a></li>
        <li><a href="parlamento.html#presidencia">Presidencia</a></li>
        <li><a href="estados.html">Estados miembros</a></li>
        <li><a href="adhesion.html">Adhesión</a></li></ul></div>
      <div><h4>Contacto</h4><ul>
        <li><a href="https://x.com/OMIparlamento">X · @OMIparlamento</a></li>
        <li><a href="#">Servidor de Discord</a></li>
        <li><a href="https://es.micronations.wiki/wiki/Organizaci%C3%B3n_de_Micronaciones_Ib%C3%A9ricas">Ficha en MicroWiki</a></li>
        <li><a href="adhesion.html#contacto">Escribir a la Secretaría</a></li></ul></div>
    </div>
    <div class="fbar">
      <span>© MMXXVI Organización de Micronaciones Ibéricas</span>
      <ul><li><a href="#">Aviso legal</a></li><li><a href="#">Privacidad</a></li><li><a href="#">Accesibilidad</a></li></ul>
    </div>
  </div>
</footer>
</body>
</html>'''

def banner(sc, h2, p, aqui):
    return f'''<div class="pagehead">
  <div class="wrap">
    <p class="migas"><a href="index.html">Portada</a> › {e(aqui)}</p>
    <span class="sc">{e(sc)}</span>
    <h2>{h2}</h2>
    <p>{p}</p>
  </div>
</div>'''

# ================================================================ PORTADA
portada = f'''<div class="lede">
  <div class="wrap">
    <div>
      <span class="sc" style="color:var(--gold-soft)">Declaración de la OMI</span>
      <h2 style="margin-top:12px">{CUANTOS.capitalize()} estados,<br>un <em>parlamento común</em></h2>
      <p class="first">La Organización de Micronaciones Ibéricas es la organización que reúne, total y exclusivamente, a las micronaciones ibéricas no simulacionistas de la península y sus islas adyacentes. Sus seis lenguas oficiales conviven en pie de igualdad y cada estado acredita delegados ante el Parlamento según su censo.</p>
      <p>Sucede a la Unión Ibérica (2007–2025) y fue refundada el 2 de julio de 2025.</p>
      <div class="actions">
        <a class="btn" href="estados.html">Ver los estados miembros</a>
        <a class="btn line" href="la-omi.html">Qué es la OMI</a>
      </div>
    </div>
    <div class="seal"><svg width="290" height="290" viewBox="0 0 200 200"><use href="#umi-emblema"/></svg></div>
  </div>
</div>

<div class="cifras">
  <div class="wrap">
    <div class="cifra"><b>XVII</b><span>Estados miembros</span></div>
    <div class="cifra"><b>357</b><span>Ciudadanos · 2026</span></div>
    <div class="cifra"><b>V</b><span>Lenguas oficiales</span></div>
    <div class="cifra"><b>0,918</b><span>Desarrollo humano</span></div>
    <div class="cifra"><b>MMXXV</b><span>Año de fundación</span></div>
  </div>
</div>

<section>
  <div class="wrap">
    <div class="head">
      <span class="sc">Oficios en ejercicio</span>
      <h2>Quién gobierna la OMI</h2>
      <div class="ornament"><span class="l"></span>❖<span class="l"></span></div>
      <p>Los tres oficios de la OMI son elegidos por el Parlamento, donde se sientan las delegaciones de los {CUANTOS} estados.</p>
    </div>
    <div class="insts">
      <div class="inst"><span class="sc">Presidencia</span><h3>Miguel Soriano</h3>
        <p class="who">Unión Carpetana</p>
        <p>Reactivó la organización en julio de 2025 y vuelve a la Presidencia tras pasar por la Secretaría del Parlamento.</p></div>
      <div class="inst"><span class="sc">Vicepresidencia</span><h3>César Sacristán</h3>
        <p class="who">Cilsur</p>
        <p>Cofundador de la OMI y primer miembro del Parlamento en ejercer dos mandatos presidenciales.</p></div>
      <div class="inst"><span class="sc">Secretaría del Parlamento</span><h3>Alejandro I de Arramendi</h3>
        <p class="who">Gaztaño</p>
        <p>Rey de Gaztaño, estado cofundador, y presidente de la OMI en 2025.</p></div>
    </div>
    <p style="text-align:center;margin-top:34px">
      <a class="btn line" href="parlamento.html">Conocer el Parlamento</a></p>
  </div>
</section>

<section class="miembros">
  <div class="wrap">
    <div class="head">
      <span class="sc">Directorio</span>
      <h2>Los estados de la OMI</h2>
      <div class="ornament"><span class="l"></span>❖<span class="l"></span></div>
      <p>Desde Galicia hasta las Baleares, de Cantabria a Viseu. Cada estrella del emblema señala uno.</p>
    </div>
    <div class="memgrid">
      {"".join(f"""<a class="mem" href="estados.html#{ancla(m[0])}">
        {escudo(m[7], m[8], nombre=m[0])}<b>{e(m[0])}</b><span>{e(m[3])}</span><i>Desde {e(m[4][-4:])}</i></a>""" for m in MIEMBROS)}
    </div>
    <div class="otros">
      <div><h4>Estado observador</h4><p>Imperio de Imbrasia, admitido en mayo de 2026, con capital en Theme.</p></div>
      <div><h4>Estado asociado</h4><p>Karnia-Rutenia, asociada de facto desde julio de 2025, con sede en Madeira.</p></div>
      <div><h4>Candidaturas</h4><p>Estados Unidos de Iberia, Antiska, Ideal e Inspinardo, en examen ante el Parlamento.</p></div>
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="head"><span class="sc">Diario de la OMI</span><h2>Crónica reciente</h2>
      <div class="ornament"><span class="l"></span>❖<span class="l"></span></div></div>
    <div class="cronica">
      <a class="art" href="cronica.html"><p class="when">14 de diciembre de 2026</p>
        <h3>Cuadricueva ingresa como decimoséptimo estado</h3>
        <p>El Parlamento ratifica la adhesión del estado vizcaíno y amplía la representación vasca de la OMI.</p></a>
      <a class="art" href="cronica.html"><p class="when">12 de diciembre de 2026</p>
        <h3>Los Estados Unidos de Iberia piden la adhesión</h3>
        <p>La unión de Árax, Fuertonia, Punto Aural y Alexland presenta candidatura formal con capital en Lux.</p></a>
      <a class="art" href="cronica.html"><p class="when">8 de diciembre de 2026</p>
        <h3>Nueva Presidencia del Parlamento</h3>
        <p>Miguel Soriano vuelve a presidir la OMI; César Sacristán pasa a la Vicepresidencia y Alejandro I de Arramendi a la Secretaría.</p></a>
    </div>
  </div>
</section>

<section class="adhesion">
  <div class="wrap">
    <div>
      <span class="sc" style="color:var(--gold-soft)">Puertas abiertas</span>
      <h2 style="margin-top:12px">¿Representas a una micronación ibérica?</h2>
      <p>Los estados aspirantes acceden a los canales públicos del Parlamento antes de cumplir los seis meses reglamentarios. La candidatura se examina y se vota en sesión.</p>
    </div>
    <a class="btn" href="adhesion.html">Presentar candidatura</a>
  </div>
</section>'''

# ================================================================ LA OMI
la_omi = banner('Qué es', 'La OMI', 'Una organización formada total y exclusivamente por micronaciones ibéricas no simulacionistas.', 'La OMI') + f'''
<section>
  <div class="wrap dos">
    <div class="prosa">
      <h3>Objeto</h3>
      <p>La Organización de Micronaciones Ibéricas es una organización intermicronacional cuyo objetivo declarado es constituir <strong>un órgano común para todas las micronaciones de la península ibérica y sus islas adyacentes</strong>.</p>
      <p>Su rasgo definitorio es la exclusividad: la OMI se forma total y exclusivamente por micronaciones ibéricas <strong>no simulacionistas</strong>, es decir, proyectos que se reivindican como entidades reales y no como ejercicios de simulación.</p>
      <div class="cita">Un órgano común para todas las micronaciones de la península y sus islas adyacentes.</div>

      <h3>Origen y sucesión</h3>
      <p>La idea se atribuye a <strong>César Sacristán</strong>, presidente de Cilsur, que la diseñó a principios de diciembre de 2024. El servidor del Parlamento se abrió el 30 de diciembre de aquel año y la organización quedó constituida el <strong>25 de enero de 2025</strong> con tres fundadores: Cilsur, Boronia y Gaztaño.</p>
      <p>Tras dos meses de inactividad la organización se disolvió el 1 de mayo de 2025, y volvió a levantarse el <strong>2 de julio de 2025</strong>. Esa segunda fundación es la que sigue vigente.</p>
      <p>La OMI sucede legalmente a la <strong>Unión Ibérica (2007–2025)</strong>, unificada en la organización el 23 de octubre de 2025. De todos los miembros de aquella, sólo el Reino Templario continúa hoy en la OMI.</p>
      <p>Puedes seguir el detalle completo en la <a href="historia.html">historia de la OMI</a>.</p>

      <h3 id="simbolos">Símbolos</h3>
      <p>La bandera se compone de tres franjas horizontales iguales —oro, blanco y rojo— con el emblema centrado sobre la franja blanca.</p>
      <svg class="bandera-grande" viewBox="0 0 900 600"><use href="#umi-bandera"/></svg>
      <p class="leyenda">Bandera de la OMI. El emblema ocupa aproximadamente un tercio del alto.</p>
      <div class="paleta">
        <div style="background:#F7B902;color:#4a3700">#F7B902</div>
        <div style="background:#FFFFFF;color:#555;border-left:1px solid var(--line);border-right:1px solid var(--line)">#FFFFFF</div>
        <div style="background:#EC220C;color:#fff">#EC220C</div>
      </div>
      <h4>El emblema</h4>
      <p>Una corona de laurel en oro, abierta por arriba y cruzada por abajo, rodea la silueta de la península ibérica con las Baleares. Sobre ella, <strong>{CUANTOS} estrellas doradas: una por cada estado miembro</strong>, situada sobre la región que ese estado reivindica.</p>
      <p>El número de estrellas cambia con la OMI. Al ingresar o salir un estado, el emblema se actualiza.</p>

      <h3 id="lenguas">Régimen lingüístico</h3>
      <p>La OMI reconoce <strong>seis lenguas oficiales en pie de igualdad</strong>: español, portugués, catalán, valenciano, gallego y euskera. Ningún idioma tiene precedencia sobre otro en el Parlamento ni en los documentos de la OMI.</p>
      <ul>
        <li><strong>Español</strong> — lengua de trabajo mayoritaria del Parlamento</li>
        <li><strong>Português</strong> — oficial en Valoria</li>
        <li><strong>Català</strong> — oficial en Pilatia</li>
        <li><strong>Valencià</strong> — oficial en La Vall</li>
        <li><strong>Galego</strong> — cooficial en Cilsur</li>
        <li><strong>Euskara</strong> — oficial en Gaztaño y La Cuadricueva</li>
      </ul>

      <h3 id="otras-lenguas">Otras lenguas de los estados miembros</h3>
      <p>Varios estados dan rango oficial o cooficial a lenguas que <strong>no son de la
      península y no lo son de la OMI</strong>. Rigen puertas adentro de cada estado y no se
      emplean en el Parlamento ni en los documentos de la organización.</p>
      <ul>
        <li><strong>Alemán</strong> — Guadalhorce</li>
        <li><strong>Árabe</strong> — Pilatia</li>
        <li><strong>Búlgaro</strong> y <strong>japonés</strong> — cooficiales en Cilsur</li>
        <li><strong>Carpetano</strong> y <strong>cosladino</strong> — Unión Carpetana</li>
        <li><strong>Esperanto</strong> — Sambea y Arjaña</li>
        <li><strong>Francés</strong> — Guadalhorce y Pilatia</li>
        <li><strong>Guadalhorcense</strong> — Guadalhorce</li>
        <li><strong>Inglés</strong> — Guadalhorce, Punto Aural y Santander</li>
        <li><strong>Latín</strong> — Santander</li>
        <li><strong>Neerlandés</strong> — Zavidia</li>
        <li><strong>Toki pona</strong> — Arjaña</li>
      </ul>
      <p>Caso aparte es el <strong>caló</strong>, lengua de la península hablada en Arjaña,
      oficial allí en una sola provincia. No figura entre las cinco de la OMI.</p>
    </div>

    <aside class="lateral">
      <h4>Datos de la OMI</h4>
      <dl>
        <dt>Fundación</dt><dd>25 de enero de 2025</dd>
        <dt>Refundación</dt><dd>2 de julio de 2025</dd>
        <dt>Predecesora</dt><dd>Unión Ibérica (2007–2025)</dd>
        <dt>Sede</dt><dd>MC-Ciudad de Cilsur</dd>
        <dt>Estados miembros</dt><dd>17</dd>
        <dt>Observadores</dt><dd>1 · Imbrasia</dd>
        <dt>Asociados</dt><dd>1 · Karnia-Rutenia</dd>
        <dt>Población</dt><dd>357 hab. (censo 2026)</dd>
        <dt>IDH</dt><dd>0,918 — muy alto</dd>
        <dt>Huso horario</dt><dd>UTC+1</dd>
        <dt>Lenguas oficiales</dt><dd>6</dd>
      </dl>
    </aside>
  </div>
</section>'''

# ================================================================ ESTADOS
fichas = '\n      '.join(f'''<article class="ficha" id="{ancla(m[0])}">
        {escudo(m[7], m[8], nombre=m[0])}
        <div><h3><a href="estado-{ancla(m[0])}.html">{e(m[0])}</a>{' <span class="fundador" title="Estado fundador de la OMI">Fundador</span>' if m[0] in FUNDADORES else ''}</h3>{'<p class="oficial">' + e(m[1]) + '</p>' if m[1] != m[0] else ''}
        <dl><dt>{'Capitales' if '·' in m[2] else 'Capital'}</dt><dd>{e(m[2])}</dd>
            <dt>Región</dt><dd>{e(m[3])}</dd>
            <dt>Ingreso</dt><dd>{e(m[4])}</dd>
            {'<dt>Refundación</dt><dd>' + e(FUNDADORES[m[0]]) + '</dd>' if m[0] in FUNDADORES else ''}
            <dt>Diputados</dt><dd>{e(m[5])}</dd>
            <dt>Lenguas</dt><dd>{e(m[6])}</dd></dl></div>
      </article>''' for m in MIEMBROS)

OTROS = [
 ('imbrasia',  'Imperio de Imbrasia',            'Observador',            '07-05-2026', 'Theme',                  'Región de Murcia · Cartagena'),
 ('karnia',    'Karnia-Rutenia',                 'Asociado <em>de facto</em>','19-07-2025','Persenburgo y Grancasa','Madeira'),
 ('iberia',    'Estados Unidos de Iberia',       'Candidato',             '12-12-2026', 'Lux',                    'Comunidad de Madrid'),
 ('antiska',   'Imperio Católico de Antiska',    'Candidato',             '22-01-2026', 'Ciudad de Fragauhston',  'A Coruña · Castellón · Huelva · Las Palmas'),
 (None,        'República Cantonal del Ideal',    'Candidato',             '03-09-2026', 'Parquerales',            'Región de Murcia'),
 ('inspinardo','Rep. Democrática de Inspinardo',  'Candidato',             '03-09-2026', 'Inspinardo',             'Región de Murcia'),
]

# Las cuatro naciones que forman los Estados Unidos de Iberia. No son miembros
# sueltos de la OMI: concurren como una sola y por eso ocupan una sola fila en la
# tabla de otros estatutos. Árax nunca mandó sus datos: se dice, no se inventan.
CONSTITUYENTES = [
 (None,        'Árax',                             '—',               '—',
  'Áraxino',                   'Su delegación no ha mandado datos.'),
 ('fuertonia', 'República de Fuertonia',           'Nuevo Alberche',  'C. de Madrid · Castilla y León (Ávila)',
  'Español',                   'Candidata por derecho propio desde el 17-07-2026. Preside Gabi Barriuso.'),
 ('puntoaural','Punto Aural',                      'Costà',           'Catalunya · Barcelona',
  'Català, español, inglés',   'Miembro pleno del 09-08-2026 hasta integrarse en la unión.'),
 ('alexland',  'República Democrática de Alexland','Alexland Centro', 'Catalunya · Tarragona',
  'Español, català cooficial', 'Candidata por derecho propio desde el 26-07-2026.'),
]


def bandera_mini(f, nombre):
    if f:
        return (f'<img class="bandera mini" src="assets/banderas/{f}.webp" width="40" height="27" '
                f'loading="lazy" decoding="async" alt="Bandera de {e(nombre)}">')
    return '<span class="bandera mini sin" title="Sin bandera publicada">—</span>'


def fila_otro(f, nombre, estatuto, desde, capital, region):
    return (f'<tr><td class="cb">{bandera_mini(f, nombre)}</td><td><b>{e(nombre)}</b></td><td>{estatuto}</td>'
            f'<td>{e(desde)}</td><td>{e(capital)}</td><td>{e(region)}</td></tr>')


def fila_constituyente(f, nombre, capital, territorio, lenguas, nota):
    return (f'<tr><td class="cb">{bandera_mini(f, nombre)}</td><td><b>{e(nombre)}</b></td>'
            f'<td>{e(capital)}</td><td>{e(territorio)}</td><td>{e(lenguas)}</td><td>{e(nota)}</td></tr>')

filas_otros = '\n        '.join(fila_otro(*o) for o in OTROS)
filas_constituyentes = '\n          '.join(fila_constituyente(*c) for c in CONSTITUYENTES)


estados = banner('Directorio', 'Estados miembros',
  f'{CUANTOS.capitalize()} estados plenos, un observador y un asociado, repartidos por la península, las Baleares y Portugal.',
  'Estados miembros') + f'''
<section>
  <div class="wrap">
    <div class="head"><span class="sc">Miembros plenos</span><h2>Los {CUANTOS}</h2>
      <div class="ornament"><span class="l"></span>❖<span class="l"></span></div>
      <p>Ordenados alfabéticamente. Cada uno acredita delegados ante el Parlamento en función de su censo.</p>
      <p class="apunte">Los dos estados fundadores, <strong>Cilsur</strong> y <strong>Gaztaño</strong>, ingresaron en la primera fundación y volvieron a entrar en la refundación del 2 de julio de 2025.</p></div>
    <div class="fichas">
      {fichas}
    </div>
  </div>
</section>

<section class="miembros">
  <div class="wrap">
    <div class="head"><span class="sc">Otros estatutos</span><h2>Observadores, asociados y candidatos</h2>
      <div class="ornament"><span class="l"></span>❖<span class="l"></span></div></div>
    <div class="scrollx">
    <table class="tabla">
      <thead><tr><th colspan="2">Estado</th><th>Estatuto</th><th>Desde</th><th>Capital</th><th>Región</th></tr></thead>
      <tbody>
        {filas_otros}
      </tbody>
    </table>
    </div>
    <p style="margin-top:18px;font-size:14.5px;color:var(--body)">Los <strong>Estados Unidos de Iberia</strong> son la unión de cuatro naciones que concurren como una sola, y por eso ocupan una única línea en la tabla. Estas son sus fichas:</p>
    <div class="scrollx" style="margin-top:12px">
    <table class="tabla">
      <thead><tr><th colspan="2">Nación constituyente</th><th>Capital</th><th>Territorio</th><th>Lenguas</th><th>Situación</th></tr></thead>
      <tbody>
        {filas_constituyentes}
      </tbody>
    </table>
    </div>
    <p style="margin-top:14px;font-size:14.5px;color:var(--body)">Ninguno tiene diputados acreditados mientras dura la candidatura. Su entrada está prevista para <strong>finales de enero de 2027</strong>: las delegaciones no coinciden en el día y el Parlamento no lo ha fijado. Las lenguas del conjunto son el español, el catalán como cooficial y el áraxino en Árax. El Ideal no tiene bandera publicada.</p>
    <p class="apunte" id="creditos" style="margin-top:22px">Las banderas las aportan las propias delegaciones. Las de <strong>Ikerlàndia</strong>, <strong>Urilandia</strong> y <strong>Santo Granate</strong> proceden de la <a href="https://es.micronations.wiki/wiki/Organizaci%C3%B3n_de_Micronaciones_Ib%C3%A9ricas" rel="noopener">microwiki de micronaciones</a> y se reutilizan bajo licencia <a href="https://creativecommons.org/licenses/by-sa/4.0/deed.es" rel="license noopener">CC BY-SA 4.0</a>. Si una delegación prefiere que se retire la suya o enviar otra versión, basta con decirlo.</p>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="head"><span class="sc">Archivo</span><h2>Antiguos miembros</h2>
      <div class="ornament"><span class="l"></span>❖<span class="l"></span></div></div>
    <div class="scrollx">
    <table class="tabla">
      <thead><tr><th>Estado</th><th>Ingreso</th><th>Salida</th><th>Motivo</th></tr></thead>
      <tbody>
        <tr><td><b>Alcalá</b> (RDSA)</td><td>02-07-2025</td><td>20-09-2025</td><td>Integrado en la Unión Carpetana</td></tr>
        <tr><td><b>Rascafría</b></td><td>02-07-2025</td><td>20-09-2025</td><td>Integrado en la Unión Carpetana</td></tr>
        <tr><td><b>República de Boronia</b></td><td>25-01-2025</td><td>01-05-2025</td><td>Disolución de la primera fundación</td></tr>
      </tbody>
    </table>
    </div>
  </div>
</section>

<section class="adhesion">
  <div class="wrap">
    <div><span class="sc" style="color:var(--gold-soft)">Ampliación</span>
      <h2 style="margin-top:12px">La OMI sigue creciendo</h2>
      <p>Cuadricueva fue el decimoséptimo estado en incorporarse, en diciembre de 2026. Las candidaturas se examinan y se votan en sesión del Parlamento.</p></div>
    <a class="btn" href="adhesion.html">Cómo adherirse</a>
  </div>
</section>'''

# ================================================================ PARLAMENTO
filas_dip = '\n        '.join(
  f'<tr><td><b>{e(m[0])}</b></td><td>{e(m[3])}</td><td class="num">{e(m[5])}</td><td>{e(m[4])}</td></tr>'
  for m in sorted(MIEMBROS, key=lambda x: (-(int(x[5]) if x[5].isdigit() else -1), x[0])))
total_dip = sum(int(m[5]) for m in MIEMBROS if m[5].isdigit())

parlamento = banner('Institución', 'El Parlamento', 'El órgano legislativo de la OMI, donde se sientan las delegaciones de los {CUANTOS} estados.', 'Parlamento') + f'''
<section>
  <div class="wrap dos">
    <div class="prosa">
      <h3>Qué hace</h3>
      <p>El Parlamento de la OMI es su <strong>poder legislativo</strong>. Aprueba las adhesiones de nuevos estados, elige la Presidencia, la Vicepresidencia y la Secretaría, y resuelve las crisis entre miembros.</p>
      <p>Cada estado acredita <strong>delegados en función de su censo</strong>. Algunos estados tienen derecho a más escaños de los que ocupan: la representación efectiva depende de que el estado designe a sus diputados.</p>
      <p>La sede está en MC-Ciudad de Cilsur. Durante la presidencia de Alejandro de Arramendi se construyó la sede parlamentaria en Minecraft.</p>

      <h3 id="presidencia">La Presidencia</h3>
      <p>Elegida por el Parlamento. La preside <strong>Miguel Soriano</strong>, de la Unión Carpetana, que ya reactivó la organización en julio de 2025 y vuelve al cargo tras pasar por la Secretaría. <strong>César Sacristán</strong>, cofundador y primer miembro en ejercer dos mandatos presidenciales, ocupa ahora la Vicepresidencia.</p>
    </div>
    <aside class="lateral">
      <h4>Composición actual</h4>
      <dl>
        <dt>Presidente</dt><dd>Miguel Soriano · U. Carpetana</dd>
        <dt>Vicepresidente</dt><dd>César Sacristán · Cilsur</dd>
        <dt>Secretario</dt><dd>Alejandro I de Arramendi · Gaztaño</dd>
        <dt>Delegaciones</dt><dd>{len(MIEMBROS)}</dd>
        <dt>Escaños acreditados</dt><dd>{total_dip}</dd>
        <dt>Sede</dt><dd>MC-Ciudad de Cilsur</dd>
      </dl>
    </aside>
  </div>
</section>

<section class="miembros">
  <div class="wrap">
    <div class="head"><span class="sc">Escaños</span><h2>Reparto por estado</h2>
      <div class="ornament"><span class="l"></span>❖<span class="l"></span></div></div>
    <div class="scrollx">
    <table class="tabla">
      <caption>Delegaciones acreditadas</caption>
      <thead><tr><th>Estado</th><th>Región</th><th class="num">Diputados</th><th>Ingreso</th></tr></thead>
      <tbody>
        {filas_dip}
      </tbody>
    </table>
    </div>
    <p style="margin-top:16px;font-size:14.5px;color:var(--body)">Urilandia no ha designado diputado todavía y figura con cero escaños.</p>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="head"><span class="sc">Series históricas</span><h2>Quién ha ocupado cada oficio</h2>
      <div class="ornament"><span class="l"></span>❖<span class="l"></span></div></div>

    <div class="scrollx" style="margin-bottom:40px">
    <table class="tabla">
      <caption>Presidencia</caption>
      <thead><tr><th class="num">#</th><th>Titular</th><th>Estado</th><th>Partido</th><th>Mandato</th></tr></thead>
      <tbody>
        <tr><td class="num">1</td><td><b>César Sacristán</b></td><td>Cilsur</td><td>Centro Cilsuriano</td><td>25-01-2025 — 01-05-2025</td></tr>
        <tr><td class="num">2</td><td><b>Alejandro de Arramendi</b></td><td>Gaztaño</td><td>P. Nacional Conservador</td><td>07-07-2025 — 26-10-2025</td></tr>
        <tr><td class="num">3</td><td><b>Miguel Soriano</b></td><td>Unión Carpetana</td><td>Izquierda Unida Alcalaína</td><td>26-10-2025 — 18-02-2026</td></tr>
        <tr><td class="num">—</td><td>Alejandro de Arramendi <em>(interino)</em></td><td>Gaztaño</td><td>P. de la Izquierda</td><td>06-12-2025 — 18-02-2026</td></tr>
        <tr><td class="num">4</td><td><b>César Sacristán</b></td><td>Cilsur</td><td>Nuevo Camino</td><td>18-02-2026 — 2026</td></tr>
        <tr><td class="num">5</td><td><b>Miguel Soriano</b></td><td>Unión Carpetana</td><td>—</td><td class="hoy">fecha por confirmar — en ejercicio</td></tr>
      </tbody>
    </table>
    </div>

    <div class="scrollx" style="margin-bottom:40px">
    <table class="tabla">
      <caption>Vicepresidencia</caption>
      <thead><tr><th class="num">#</th><th>Titular</th><th>Estado</th><th>Mandato</th></tr></thead>
      <tbody>
        <tr><td class="num">1</td><td><b>Miguel Soriano</b></td><td>Alcalá / U. Carpetana</td><td>30-07-2025 — 26-10-2025</td></tr>
        <tr><td class="num">2</td><td><b>Alejandro de Arramendi</b></td><td>Gaztaño</td><td>26-10-2025 — 29-07-2026</td></tr>
        <tr><td class="num">3</td><td><b>Marcos Postigo Sánchez</b></td><td>Arjaña</td><td>01-08-2026 — 2026</td></tr>
        <tr><td class="num">4</td><td><b>César Sacristán</b></td><td>Cilsur</td><td class="hoy">fecha por confirmar — en ejercicio</td></tr>
      </tbody>
    </table>
    </div>

    <div class="scrollx" id="actas">
    <table class="tabla">
      <caption>Secretaría del Parlamento</caption>
      <thead><tr><th class="num">#</th><th>Titular</th><th>Estado</th><th>Mandato</th></tr></thead>
      <tbody>
        <tr><td class="num">1</td><td><b>Alejandro I de Gaztaño</b></td><td>Gaztaño</td><td>25-01-2025 — 02-03-2025</td></tr>
        <tr><td class="num">2</td><td><b>César Sacristán</b></td><td>Cilsur</td><td>07-07-2025 — 18-02-2026</td></tr>
        <tr><td class="num">3</td><td><b>Alexandru Tatomir</b></td><td>Unión Carpetana</td><td>18-02-2026 — 08-06-2026</td></tr>
        <tr><td class="num">4</td><td><b>Marcos Postigo Sánchez</b></td><td>Arjaña</td><td>08-06-2026 — 08-07-2026</td></tr>
        <tr><td class="num">5</td><td><b>Miguel Soriano</b></td><td>Unión Carpetana</td><td>08-07-2026 — 2026</td></tr>
        <tr><td class="num">6</td><td><b>Alejandro I de Arramendi</b></td><td>Gaztaño</td><td class="hoy">fecha por confirmar — en ejercicio</td></tr>
      </tbody>
    </table>
    </div>
  </div>
</section>

<section class="miembros">
  <div class="wrap">
    <div class="head"><span class="sc">Grupos</span><h2>Partidos del Parlamento</h2>
      <div class="ornament"><span class="l"></span>❖<span class="l"></span></div></div>
    <div class="prosa" style="max-width:none">
      <ul style="columns:2;column-gap:46px">
        <li><strong>Nuevo Camino</strong> — coalición de gobierno desde 2026</li>
        <li><strong>Pacto Ibérico</strong> — grupo de la Secretaría actual</li>
        <li><strong>Iberia Vnita</strong></li>
        <li><strong>Partido Unificado de la OMI</strong> — disuelto por inactividad</li>
        <li><strong>Partido de la Izquierda de la OMI</strong> (PSU)</li>
        <li><strong>Partido Nacional Conservador</strong> (PNC)</li>
        <li><strong>Partido Nacionalista Arjañés</strong> (PNA)</li>
        <li><strong>Izquierda Unida Carpetana</strong> (IUC)</li>
        <li><strong>Centro Cilsuriano</strong> (CC)</li>
      </ul>
    </div>
  </div>
</section>'''

# ================================================================ HISTORIA
HITOS = [
 ('2007–2025','La Unión Ibérica','Predecesora legal de la organización. Se unifica en la OMI el 23 de octubre de 2025. De sus miembros, sólo el Reino Templario continúa hoy.'),
 ('XII · 2024','La idea','César Sacristán, presidente de Cilsur, diseña el proyecto. El servidor del Parlamento se abre el 30 de diciembre.'),
 ('25 · I · 2025','Primera fundación','A las 20:00, Cilsur, Boronia y Gaztaño constituyen la organización. Alejandro I de Gaztaño asume la Secretaría.'),
 ('1 · V · 2025','Disolución','Tras dos meses de inactividad la organización queda suspendida hasta nuevo aviso.'),
 ('2 · VII · 2025','Refundación','César Sacristán contacta con Miguel Soriano, que reactiva el servidor y la organización. Ingresan Rascafría y Pilatia.'),
 ('7 · VII · 2025','Primer gobierno','Alejandro de Arramendi es elegido presidente y César Sacristán, secretario. Termina el mandato provisional.'),
 ('18 · VII · 2025','Crisis de Gaztaño','El Reino de Gaztaño sale de la OMI como República Popular Democrática; regresará bajo el Nuevo Régimen.'),
 ('20 · IX · 2025','Nace la Unión Carpetana','Alcalá y Rascafría se fusionan en un solo estado miembro.'),
 ('17 · X · 2025','Dimisión','Alejandro de Arramendi adelanta las elecciones y dimite, quedando en funciones.'),
 ('23 · X · 2025','Unificación con la Unión Ibérica','La organización predecesora se integra en la OMI. Ingresa el Reino Templario.'),
 ('26 · X · 2025','Nuevos símbolos','Miguel Soriano asume la presidencia, rediseña el emblema y la bandera y presenta Iberovisión. Se funda la Universidad Ibérica.'),
 ('18 · II · 2026','Segundo mandato','César Sacristán vuelve a la presidencia. Comienza la etapa de estabilidad institucional.'),
 ('1 · VIII · 2026','Zavidia y nueva vicepresidencia','Ingresa el Reino de Zavidia y Marcos Postigo asume la Vicepresidencia.'),
 ('14 · XII · 2026','Diecisiete','Cuadricueva ingresa como decimoséptimo estado miembro de la OMI.'),
]
tl = '\n      '.join(f'''<div class="tl-item"><p class="y">{e(a)}</p><h3>{e(t)}</h3><p>{e(d)}</p></div>'''
                   for a,t,d in HITOS)

historia = banner('Anales', 'Historia de la OMI',
  f'De la Unión Ibérica de 2007 a los {CUANTOS} estados de hoy, pasando por una disolución y una refundación.',
  'Historia') + f'''
<section class="historia">
  <div class="wrap">
    <div class="tl">
      {tl}
    </div>
  </div>
</section>

<section>
  <div class="wrap dos">
    <div class="prosa">
      <h3>Las dos fundaciones</h3>
      <p>La OMI es una organización <strong>fundada dos veces</strong>. La primera, el 25 de enero de 2025, duró poco más de tres meses y se apagó por inactividad. La segunda, el 2 de julio del mismo año, es la que sigue en pie.</p>
      <p>Entre una y otra hay una continuidad explícita: los mismos impulsores, el mismo servidor y el mismo objetivo. Por eso los estados fundadores conservan como fecha de ingreso la de enero de 2025, y no la de julio.</p>
      <h3>Las crisis</h3>
      <p>La etapa 2025 estuvo marcada por dos episodios heredados de la OTMU que afectaron a Gaztaño: la <strong>crisis de Santa Catalina</strong> y la <strong>crisis de Brándel</strong>. Ambas se resolvieron sin romper la OMI.</p>
      <p>La OMI también ha atravesado periodos de presidencia inactiva, cubiertos mediante presidencias interinas, y la disolución de su principal partido por falta de actividad.</p>
    </div>
    <aside class="lateral">
      <h4>Hitos</h4>
      <dl>
        <dt>Fundaciones</dt><dd>2</dd>
        <dt>Presidencias</dt><dd>5 mandatos · 3 personas</dd>
        <dt>Secretarías</dt><dd>5 mandatos</dd>
        <dt>Estados fundadores</dt><dd>Cilsur, Boronia, Gaztaño</dd>
        <dt>Fundadores vigentes</dt><dd>Cilsur y Gaztaño</dd>
        <dt>Proyectos comunes</dt><dd>Iberovisión<br>Universidad Ibérica</dd>
      </dl>
    </aside>
  </div>
</section>'''

# ================================================================ CRÓNICA
NOTICIAS = [
 ('14 de diciembre de 2026','Adhesión','Cuadricueva ingresa como decimoséptimo estado miembro',
  'El Parlamento ratifica la adhesión del estado vizcaíno, que eleva a tres la representación vasca de la OMI y acredita dos diputados.'),
 ('12 de diciembre de 2026','Candidaturas','Los Estados Unidos de Iberia formalizan su candidatura',
  'La unión de Árax, Fuertonia, Punto Aural y Alexland presenta su solicitud de ingreso con capital en Lux, en la Comunidad de Madrid.'),
 ('8 de diciembre de 2026','Presidencia','Declaración al cierre del segundo año de la refundación',
  'César Sacristán comparece ante el Parlamento para hacer balance de su segundo mandato, centrado en el orden y la estabilidad institucional.'),
 ('10 de agosto de 2026','Adhesión','La Vall se incorpora a la OMI',
  'El estado valenciano obtiene un escaño en el Parlamento, el tercero de la Comunidad Valenciana junto a Sambea y el Reino Templario.'),
 ('1 de agosto de 2026','Instituciones','Marcos Postigo asume la Vicepresidencia',
  'El diputado por Arjaña releva a Alejandro de Arramendi, que ocupaba el cargo desde octubre de 2025.'),
 ('8 de julio de 2026','Instituciones','Miguel Soriano, nuevo secretario del Parlamento',
  'El representante de la Unión Carpetana gana la elección del 7 de julio y vuelve a un oficio de la OMI tras su etapa como presidente.'),
]
arts = '\n      '.join(f'''<a class="art" href="#"><p class="when">{e(f)} · {e(c)}</p>
        <h3>{e(t)}</h3><p>{e(d)}</p></a>''' for f,c,t,d in NOTICIAS)

cronica = banner('Diario de la OMI', 'Crónica',
  'Comunicados del Parlamento, de la Presidencia y de los estados miembros.', 'Crónica') + f'''
<section>
  <div class="wrap">
    <div class="cronica">
      {arts}
    </div>
    <p style="text-align:center;margin-top:46px;color:var(--body);font-size:14.5px">
      Las entradas anteriores a julio de 2026 están en el archivo del Parlamento.</p>
  </div>
</section>'''

# ================================================================ ADHESIÓN
adhesion = banner('Ampliación', 'Adhesión a la OMI',
  'Cómo se incorpora una micronación ibérica, qué requisitos debe cumplir y cuánto tarda el proceso.',
  'Adhesión') + '''
<section>
  <div class="wrap dos">
    <div class="prosa">
      <h3>Quién puede adherirse</h3>
      <p>La OMI está abierta a toda micronación <strong>ibérica y no simulacionista</strong>: proyectos radicados en la península, sus islas adyacentes o Portugal, que se reivindiquen como entidades reales.</p>
      <p>El carácter no simulacionista es el requisito que define a la OMI y no admite excepción.</p>

      <h3>El proceso</h3>
      <div class="pasos">
        <div class="paso"><div><h4>Presentar la candidatura</h4>
          <p>El estado aspirante se dirige a la Secretaría del Parlamento y aporta sus datos básicos: nombre oficial, capital, territorio reivindicado, forma de gobierno, lenguas y censo.</p></div></div>
        <div class="paso"><div><h4>Periodo de candidato</h4>
          <p>Durante seis meses el estado figura como candidato oficial. En ese plazo puede acceder a los canales públicos del Parlamento antes incluso de cumplirlos.</p></div></div>
        <div class="paso"><div><h4>Examen y votación</h4>
          <p>El Parlamento examina la candidatura y la somete a votación en sesión. La admisión requiere el acuerdo de la cámara.</p></div></div>
        <div class="paso"><div><h4>Acreditación de delegados</h4>
          <p>Admitido el estado, designa a sus diputados según su censo y se incorpora al trabajo ordinario del Parlamento.</p></div></div>
      </div>

      <h3>Otros estatutos</h3>
      <p>No toda incorporación es plena. La OMI reconoce dos figuras más:</p>
      <ul>
        <li><strong>Estado observador</strong> — asiste a las sesiones sin voto. Hoy lo es el Imperio de Imbrasia.</li>
        <li><strong>Estado asociado</strong> — vinculado a la OMI sin formar parte de ella, con acceso al foro privado. Hoy lo es Karnia-Rutenia.</li>
      </ul>

      <h3 id="contacto">Escribir a la Secretaría</h3>
      <p>Rellena la solicitud y la Secretaría del Parlamento la recibirá directamente.
        También puedes dirigirte al servidor de Discord del Parlamento o a
        <a href="https://x.com/OMIparlamento">@OMIparlamento</a>.</p>
      <p class="epag-p">El portal se publica desde GitHub y el formulario vive allí.
      Al enviarlo se abre una solicitud que estudia la Secretaría del Parlamento.</p>
      <p class="epag-p">
        <a class="btn" href="https://github.com/{REPO_GITHUB}/issues/new?template=adhesion.yml"
           rel="noopener">Abrir la solicitud de adhesión</a></p>
      <p class="epag-p" style="font-size:14px">Hace falta una cuenta de GitHub, que es
      gratuita. Si preferís no crearla, escribid a
      <a href="https://x.com/OMIparlamento" rel="noopener">@OMIparlamento</a> y la
      Secretaría cursa la solicitud por vosotros.</p>
    </div>

    <aside class="lateral">
      <h4>En cifras</h4>
      <dl>
        <dt>Plazo de candidatura</dt><dd>6 meses</dd>
        <dt>Candidaturas abiertas</dt><dd>4</dd>
        <dt>Última adhesión</dt><dd>Cuadricueva<br>14 de diciembre de 2026</dd>
        <dt>Admisiones en 2026</dt><dd>9 estados</dd>
        <dt>Decide</dt><dd>El Parlamento, en sesión</dd>
      </dl>
    </aside>
  </div>
</section>'''

gracias = banner('Candidatura recibida', 'Gracias',
  'Vuestra solicitud ha llegado a la Secretar\u00eda del Parlamento de la OMI.', 'Gracias') + \
"""
<section>
  <div class="wrap prosa" style="text-align:center">
    <h3>Qu\u00e9 pasa ahora</h3>
    <p>La Secretar\u00eda revisar\u00e1 los datos y se pondr\u00e1 en contacto con vosotros. A partir de ah\u00ed
    empieza el periodo de seis meses como estado candidato, durante el cual pod\u00e9is acceder a los
    canales p\u00fablicos del Parlamento.</p>
    <p>Si en unos d\u00edas no hab\u00e9is recibido respuesta, escribid a
    <a href="https://x.com/OMIparlamento">@OMIparlamento</a>.</p>
    <p style="margin-top:34px">
      <a class="btn" href="index.html">Volver a la portada</a>
      <a class="btn line" href="adhesion.html">Leer el proceso</a></p>
  </div>
</section>"""


# Campos que debería tener toda ficha completa; los que falten se piden al final.
DESEABLES = [('jefe','jefe de Estado'), ('gobierno','forma de gobierno'),
             ('lema','lema'), ('fundacion','fecha de fundación'),
             ('moneda','moneda'), ('habitantes','número de habitantes')]

ETIQUETAS = [('jefe','Jefe de Estado'), ('gobierno','Forma de gobierno'),
             ('lema','Lema'), ('fundacion','Fundación'), ('moneda','Moneda'),
             ('habitantes','Habitantes'), ('norma','Norma fundamental'),
             ('territorios','Territorios internos'), ('patrona','Patrona'),
             ('deporte','Deporte nacional')]

def pagina_estado(m):
    corto, oficial, capital, region, ingreso, dip, lenguas, ini, color = m
    d = DETALLE.get(corto, {})
    arch = 'estado-' + ancla(corto) + '.html'

    img = BANDERAS.get(corto)
    if img:
        ensena = ('<img class="epag-bandera" src="assets/banderas/' + img + '.webp" '
                  'width="300" height="200" alt="Bandera de ' + e(corto) + '">')
        pie = 'Bandera nacional'
    else:
        ensena = ('<span class="epag-bandera sin" style="background:' + color + '">'
                  + e(ini) + '</span>')
        pie = 'Sin bandera publicada'

    fund = ('<dt>Refundación</dt><dd>' + e(FUNDADORES[corto]) + '</dd>'
            if corto in FUNDADORES else '')
    insignia = (' <span class="fundador" title="Estado fundador de la OMI">Fundador</span>'
                if corto in FUNDADORES else '')
    etiq_cap = 'Capitales' if '·' in capital else 'Capital'

    extra = ''.join('<dt>' + et + '</dt><dd>' + e(d[k]) + '</dd>'
                    for k, et in ETIQUETAS if d.get(k))
    if d.get('web'):
        extra += ('<dt>Sitio web</dt><dd><a href="' + d['web'] + '" rel="noopener">'
                  + e(d['web'].split('//')[-1]) + '</a></dd>')
    bloque_extra = ('\n  <section class="wrap epag-seccion">\n'
                    '    <h3 class="epag-h3">Más datos</h3>\n'
                    '    <dl class="epag-dl">' + extra + '</dl>\n'
                    '  </section>') if extra else ''

    bloque_ens = ''
    if d.get('ensenas'):
        tarj = '\n      '.join(
            '<figure><img src="assets/banderas/' + a + '.webp" width="180" height="120" '
            'loading="lazy" alt="' + e(t) + ' de ' + e(corto) + '">'
            '<figcaption>' + e(t) + '</figcaption></figure>'
            for a, t in d['ensenas'])
        bloque_ens = ('\n  <section class="wrap epag-seccion">\n'
                      '    <h3 class="epag-h3">Enseñas</h3>\n'
                      '    <div class="epag-ensenas">\n      ' + tarj + '\n    </div>\n'
                      '  </section>')

    # una delegación puede mandar varios nombres separados por comas
    if d.get('diputado'):
        varios = ',' in d['diputado'] or ' y ' in d['diputado']
        quien = (' Sus diputados acreditados son <strong>' if varios
                 else ' Su diputado acreditado es <strong>') + e(d['diputado']) + '</strong>.'
    else:
        quien = ''
    if dip == '0':
        rep = ('<strong>' + e(corto) + '</strong> no ha designado diputado todavía, '
               'así que no ocupa escaño en el Parlamento.')
    elif dip == '1':
        rep = ('<strong>' + e(corto) + '</strong> ocupa <strong>un escaño</strong> '
               'en el Parlamento.' + quien)
    else:
        rep = ('<strong>' + e(corto) + '</strong> ocupa <strong>' + e(dip)
               + ' escaños</strong> en el Parlamento.' + quien)
    if d.get('cargo'):
        rep += ' ' + d['cargo']

    faltan = [et for k, et in DESEABLES if not d.get(k)]
    if faltan:
        lista = (faltan[0] if len(faltan) == 1
                 else ', '.join(faltan[:-1]) + ' ni ' + faltan[-1])
        hueco = ('\n  <section class="wrap epag-seccion">\n'
                 '    <div class="epag-falta">\n'
                 '      <h3>Esta ficha está incompleta</h3>\n'
                 '      <p>De ' + e(corto) + ' no consta ' + lista + '. Si representas a '
                 'este estado y quieres completarla, haz llegar los datos que falten a la '
                 'Secretaría: se publican tal y como los mande la delegación.</p>\n'
                 '      <p><a class="btn line" href="ficha.html">Completar esta ficha</a></p>\n'
                 '    </div>\n  </section>')
    else:
        hueco = ''

    fuente = ('<p class="epag-fuente">Datos facilitados por ' + e(d['fuente']) + '.</p>'
              if d.get('fuente') else
              '<p class="epag-fuente">Datos tomados de la microwiki de la OMI; la '
              'delegación no los ha confirmado todavía.</p>')

    cuerpo = ('<div class="pagehead">\n    <div class="wrap">\n'
      '      <p class="migas"><a href="index.html">Portada</a> › '
      '<a href="estados.html">Estados miembros</a> › ' + e(corto) + '</p>\n'
      '      <span class="sc">Estado miembro</span>\n'
      '      <h2>' + e(corto) + insignia + '</h2>\n'
      '      <p>' + (e(oficial) if oficial != corto else 'Miembro de pleno derecho de la OMI') + '</p>\n'
      '    </div>\n  </div>\n\n'
      '  <section class="wrap epag-cabeza">\n'
      '    <figure class="epag-ensena">' + ensena + '<figcaption>' + pie + '</figcaption></figure>\n'
      '    <dl class="epag-dl">\n'
      '      <dt>' + etiq_cap + '</dt><dd>' + e(capital) + '</dd>\n'
      '      <dt>Territorio reivindicado</dt><dd>' + e(region) + '</dd>\n'
      '      <dt>Ingreso en la OMI</dt><dd>' + e(ingreso) + '</dd>\n'
      '      ' + fund + '\n'
      '      <dt>Diputados</dt><dd>' + e(dip) + '</dd>\n'
      '      <dt>Lenguas oficiales</dt><dd>' + e(lenguas) + '</dd>\n'
      '    </dl>\n  </section>\n\n'
      '  <section class="wrap epag-seccion">\n'
      '    <h3 class="epag-h3">En el Parlamento</h3>\n'
      '    <p class="epag-p">' + rep + '</p>\n'
      '    <p class="epag-p"><a class="btn line" href="parlamento.html">Ver el Parlamento</a></p>\n'
      '  </section>'
      + bloque_extra + bloque_ens + hueco +
      '\n  <section class="wrap epag-seccion">\n    ' + fuente + '\n'
      '    <p class="epag-p"><a href="estados.html">← Volver a los estados miembros</a></p>\n'
      '  </section>')

    titulo = corto + ' · Organización de Micronaciones Ibéricas'
    desc = (oficial + ', estado miembro de la OMI desde el ' + ingreso
            + '. Capital: ' + capital + '. Territorio: ' + region + '.')
    return arch, titulo, desc, cuerpo

# ======================================================= formulario de ficha
# Para estados YA miembros que quieren completar o corregir su ficha.
# Los name= coinciden con las claves de datos/delegaciones.json: _importar.py
# los vuelca sin traducir nada.
CAMPOS_FICHA = [
 ('oficial',    'Nombre oficial completo', 'Reino de…',                       90),
 ('capital',    'Capital o capitales',     'Separa varias con ·',             90),
 ('region',     'Territorio reivindicado', 'Comunidad autónoma y provincia',  120),
 ('lenguas',    'Lenguas oficiales',       'Castellano, euskara…',            90),
 ('diputados',  'Diputados acreditados',   'Un número; 0 si no tenéis',        3),
 ('diputado',   'Nombre del diputado',     'Si ya está designado',            90),
 ('jefe',       'Jefe de Estado',          'Rey…, Presidente…',               90),
 ('gobierno',   'Forma de gobierno',       'Monarquía, república…',           60),
 ('lema',       'Lema',                    '',                                90),
 ('fundacion',  'Fecha de fundación',      'Del estado, no del ingreso',      60),
 ('moneda',     'Moneda',                  '',                                40),
 ('habitantes', 'Habitantes',              '',                                 6),
 ('norma',      'Norma fundamental',       'Constitución, fueros…',           60),
 ('territorios','Territorios internos',    'Provincias o regiones propias',  160),
 ('patrona',    'Patrón o patrona',        '',                                60),
 ('deporte',    'Deporte nacional',        '',                                60),
 ('web',        'Sitio web',               'https://',                        90),
]

def _campo(n, et, ph, ml):
    ph = f' placeholder="{e(ph)}"' if ph else ''
    return (f'<div class="fila"><label for="f-{n}">{e(et)}</label>'
            f'<input id="f-{n}" name="{n}" maxlength="{ml}"{ph}></div>')

_opciones = '\n            '.join(
    f'<option value="{e(m[0])}">{e(m[0])}</option>' for m in MIEMBROS)
_campos = '\n          '.join(_campo(*c) for c in CAMPOS_FICHA)

_lista_campos = '\n        '.join(
    f'<li><strong>{e(et)}</strong></li>' for _, et, _, _ in CAMPOS_FICHA)

ficha_form = banner('Delegaciones', 'Completar la ficha de un estado',
  'Para los estados que ya son miembros. Lo que mande la delegación sustituye a lo que figure en el sitio.',
  'Ficha de estado') + f"""
  <section>
    <div class="wrap" style="max-width:760px">
      <p class="epag-p">Rellenad solo lo que queráis cambiar o añadir: <strong>los campos
      vacíos no borran nada</strong>, se quedan como están.</p>

      <h3 class="epag-h3">Cómo enviarla</h3>
      <p class="epag-p">El portal se publica desde GitHub, y el formulario vive allí. Al
      enviarlo se abre una incidencia con vuestros datos; la Secretaría comprueba que
      quien escribe representa al estado y, en cuanto lo aprueba, la página de vuestro
      estado se actualiza sola.</p>
      <p class="epag-p">
        <a class="btn" href="https://github.com/{REPO_GITHUB}/issues/new?template=ficha.yml"
           rel="noopener">Abrir el formulario</a></p>
      <p class="epag-p" style="font-size:14px">Hace falta una cuenta de GitHub, que es
      gratuita. Si preferís no crearla, mandad los datos por Discord a la Secretaría y
      los cursa por vosotros.</p>

      <h3 class="epag-h3">Qué podéis rellenar</h3>
      <ul class="epag-lista">
        {_lista_campos}
      </ul>
      <p class="epag-p" style="font-size:14px">La <strong>fecha de ingreso</strong> no
      está en la lista a propósito: la fija el Parlamento al admitiros, no la delegación.
      Si creéis que la que figura es incorrecta, decídselo a la Secretaría.</p>

      <p class="nota">Lo que enviéis se publica tal cual en la página de vuestro estado,
      con la fecha y la mención de que lo facilitó la delegación. El contacto y las notas
      no se publican.</p>
    </div>
  </section>"""

gracias_ficha = banner('Ficha recibida', 'Gracias',
  'Los datos han llegado a la Secretaría del Parlamento de la OMI.', 'Ficha recibida') + """
  <section>
    <div class="wrap prosa" style="text-align:center">
      <h3>Qué pasa ahora</h3>
      <p>La Secretaría comprobará que quien escribe representa al estado y publicará los
      datos en su página. Lo enviado por una delegación sustituye a lo que hubiera antes.</p>
      <p>Si veis algo mal publicado, volved a enviar el formulario: el último envío manda.</p>
      <p style="margin-top:34px">
        <a class="btn" href="estados.html">Ver los estados miembros</a>
        <a class="btn line" href="index.html">Volver a la portada</a></p>
    </div>
  </section>"""

# ================================================================ escritura
# ---- La Voz de Iberia ------------------------------------------------
# El periódico se dibuja en js/voz.js, no aquí. Aquí solo queda el hueco.
#
# Antes se armaba en este archivo a partir de datos/voz.json. Desde que la
# redacción puede publicar números desde la web, hace falta dibujarlo en el
# navegador, y mantener dos plantillas del mismo periódico es la forma segura
# de que acaben enseñando cosas distintas. Hay una sola, y está en js/voz.js.
#
# js/voz.js lee primero Firestore (lo último publicado) y, si no contesta,
# datos/voz.json, que _reunir.sh copia al sitio como voz.json.

VOZ_CUERPO = '''
<div class="voz"><div class="voz-wrap" id="voz">
  <p class="voz-cargando">Cargando el número…</p>
</div></div>

<script type="module">
import { monta } from './js/voz.js';
const raiz = document.getElementById('voz');
try {
  await monta(raiz);
} catch (e) {
  raiz.innerHTML = '<p class="voz-cargando">No se ha podido cargar el número. '
    + 'Prueba a recargar la página.</p>';
}
</script>
'''

# ---- OMI-Cuentas: entrada y panel de delegación ---------------------
ENTRADA_CUERPO = '''
<div class="cu">
  <h2>Acceso de delegaciones</h2>
  <p class="cu-sub">Cada estado miembro tiene una cuenta. Entra con el correo que
  registró la Secretaría para completar o corregir la ficha de tu estado.</p>

  <div class="cu-caja">
    <div id="aviso" class="cu-aviso" hidden></div>

    <form id="entrar">
      <div class="cu-campo">
        <label for="correo">Correo de la delegación</label>
        <input id="correo" type="email" autocomplete="username" required>
      </div>
      <div class="cu-campo">
        <label for="clave">Contraseña</label>
        <input id="clave" type="password" autocomplete="current-password" required>
      </div>
      <div class="cu-fila">
        <button class="cu-bot" id="btn" type="submit">Entrar</button>
        <button class="cu-enlace" id="olvido" type="button">He olvidado la contraseña</button>
        <a class="cu-enlace" href="registro.html">Dar de alta mi delegación</a>
      </div>
    </form>
  </div>

  <p class="cu-nota" style="margin-top:22px">¿Tu estado no tiene cuenta todavía?
  Escribe a la Secretaría. Mientras tanto, la ficha se puede mandar por
  <a href="ficha.html">el formulario abierto</a>.</p>
</div>

<script type="module">
import { arranca, aviso, enCastellano } from './js/omi-cuentas.js';

const caja = document.getElementById('aviso');
const form = document.getElementById('entrar');
const btn  = document.getElementById('btn');
let A = null;

try {
  A = await arranca();
} catch (e) {
  aviso(caja, 'Las cuentas todavía no están configuradas. Avisa a la Secretaría.', 'info');
  form.querySelectorAll('input,button').forEach(el => el.disabled = true);
}

if (A) {
  const { auth, F } = A;
  F.onAuthStateChanged(auth, u => {
    if (u && u.emailVerified) location.replace('panel.html');
  });

  form.addEventListener('submit', async ev => {
    ev.preventDefault();
    caja.hidden = true;
    btn.disabled = true;
    btn.textContent = 'Entrando…';
    try {
      const cred = await F.signInWithEmailAndPassword(
        auth, document.getElementById('correo').value.trim(),
        document.getElementById('clave').value);
      if (!cred.user.emailVerified) {
        await F.sendEmailVerification(cred.user);
        await F.signOut(auth);
        aviso(caja, 'Antes de entrar tienes que confirmar el correo. Te hemos enviado el enlace otra vez.', 'info');
      } else {
        location.replace('panel.html');
        return;
      }
    } catch (e) {
      aviso(caja, enCastellano(e), 'mal');
    }
    btn.disabled = false;
    btn.textContent = 'Entrar';
  });

  document.getElementById('olvido').addEventListener('click', async () => {
    const c = document.getElementById('correo').value.trim();
    if (!c) { aviso(caja, 'Escribe primero tu correo y vuelve a pulsar.', 'info'); return; }
    try {
      await F.sendPasswordResetEmail(auth, c);
      aviso(caja, 'Si ese correo tiene cuenta, le llega un enlace para cambiar la contraseña.', 'bien');
    } catch (e) {
      aviso(caja, enCastellano(e), 'mal');
    }
  });
}
</script>
'''

REGISTRO_CUERPO = '''
<div class="cu">
  <h2>Dar de alta tu delegación</h2>
  <p class="cu-sub">Crea la cuenta de tu estado. Te llegará un correo de
  confirmación: hasta que lo abras, la cuenta no funciona.</p>

  <div class="cu-caja">
    <div id="aviso" class="cu-aviso" hidden></div>

    <form id="alta">
      <div class="cu-campo">
        <label for="estado">Tu micronación</label>
        <select id="estado" required>
          <option value="">Elige tu estado…</option>
''' + '\n'.join('          <option value="' + e(m[0]) + '">' + e(m[0]) + '</option>'
                for m in MIEMBROS) + '''
        </select>
        <small>Solo los estados miembros. Si el tuyo es candidato u observador,
        escribe a la Secretaría.</small>
      </div>
      <div class="cu-campo">
        <label for="correo">Correo de la delegación</label>
        <input id="correo" type="email" autocomplete="username" required>
        <small>Tiene que ser el que la Secretaría tenga registrado para tu estado.</small>
      </div>
      <div class="cu-campo">
        <label for="clave">Contraseña</label>
        <input id="clave" type="password" autocomplete="new-password" required minlength="8">
        <small>Mínimo ocho caracteres. La eliges tú; nadie más la ve.</small>
      </div>
      <div class="cu-campo">
        <label for="clave2">Repite la contraseña</label>
        <input id="clave2" type="password" autocomplete="new-password" required>
      </div>
      <div class="cu-fila">
        <button class="cu-bot" id="btn" type="submit">Crear la cuenta</button>
        <a class="cu-enlace" href="entrada.html">Ya tengo cuenta</a>
      </div>
    </form>
  </div>

  <p class="cu-nota" style="margin-top:22px">Elegir un estado aquí es una
  <strong>solicitud</strong>, no un permiso. La cuenta solo queda vinculada si el
  correo coincide con el que la Secretaría registró para ese estado. Si no coincide,
  la cuenta se crea pero no da acceso a ninguna ficha.</p>
</div>

<script type="module">
import { arranca, aviso, enCastellano } from './js/omi-cuentas.js';

const caja = document.getElementById('aviso');
const form = document.getElementById('alta');
const btn  = document.getElementById('btn');
let A = null;

try {
  A = await arranca();
} catch (e) {
  aviso(caja, 'Las cuentas todavía no están configuradas. Avisa a la Secretaría.', 'info');
  form.querySelectorAll('input,select,button').forEach(el => el.disabled = true);
}

if (A) {
  const { auth, db, F } = A;

  form.addEventListener('submit', async ev => {
    ev.preventDefault();
    caja.hidden = true;

    const estado = document.getElementById('estado').value;
    const correo = document.getElementById('correo').value.trim();
    const clave  = document.getElementById('clave').value;
    const clave2 = document.getElementById('clave2').value;

    if (clave !== clave2) { aviso(caja, 'Las dos contraseñas no coinciden.', 'mal'); return; }
    if (clave.length < 8) { aviso(caja, 'La contraseña necesita al menos ocho caracteres.', 'mal'); return; }

    btn.disabled = true;
    btn.textContent = 'Creando…';
    try {
      const cred = await F.createUserWithEmailAndPassword(auth, correo, clave);

      // El estado que pide queda en el perfil. Es solo la solicitud: el permiso
      // lo da la invitación, y se comprueba en el primer acceso, cuando el
      // correo ya está confirmado (las reglas lo exigen).
      await F.updateProfile(cred.user, { displayName: estado });
      await F.sendEmailVerification(cred.user);
      await F.signOut(auth);
      form.reset();

      aviso(caja, 'Cuenta creada para ' + estado + '. Te hemos mandado un correo a '
        + correo + ': ábrelo para confirmarlo y después entra con tu contraseña.', 'bien');
    } catch (e) {
      const c = (e && e.code) || '';
      aviso(caja, c.includes('email-already-in-use')
        ? 'Ese correo ya tiene cuenta. Entra desde «Ya tengo cuenta».'
        : enCastellano(e), 'mal');
    }
    btn.disabled = false;
    btn.textContent = 'Crear la cuenta';
  });
}
</script>
'''

PANEL_CUERPO = '''
<div class="cu cu-ancho">
  <h2>Tu cuenta</h2>
  <p class="cu-sub">Desde aquí tu estado hace sus cosas en la OMI: mantener su ficha
  y convocar sus reuniones.</p>

  <div id="quien" class="cu-quien" hidden>
    <div><span>Representas a</span><br><b id="nombre">—</b></div>
    <div class="cu-fila" style="margin:0">
      <button class="cu-bot cu-bot2" id="salir" type="button">Salir</button>
    </div>
  </div>

  <div class="cu-pest">
    <button class="cu-pes" id="t-ficha" type="button">Ficha del estado</button>
    <button class="cu-pes" id="t-reuniones" type="button">Reuniones</button>
    <button class="cu-pes" id="t-clave" type="button">Contraseña</button>
  </div>
  <div id="aviso" class="cu-aviso" hidden></div>

  <form id="formclave" class="cu-caja" hidden>
    <h3>Cambiar la contraseña</h3>
    <p class="cu-nota">Pedimos la actual para asegurarnos de que eres tú y no alguien
    que ha encontrado tu sesión abierta.</p>
    <div class="cu-campo">
      <label for="actual">Contraseña actual</label>
      <input id="actual" type="password" autocomplete="current-password" required>
    </div>
    <div class="cu-campo">
      <label for="nueva">Contraseña nueva</label>
      <input id="nueva" type="password" autocomplete="new-password" required minlength="8">
      <small>Mínimo ocho caracteres.</small>
    </div>
    <div class="cu-campo">
      <label for="nueva2">Repite la nueva</label>
      <input id="nueva2" type="password" autocomplete="new-password" required>
    </div>
    <div class="cu-fila">
      <button class="cu-bot" id="guardaclave" type="submit">Cambiar la contraseña</button>
      <button class="cu-enlace" id="porcorreo" type="button">Prefiero recibir un enlace por correo</button>
    </div>
  </form>

<div id="reuniones" class="cu-caja" hidden>
  <h3>Reuniones convocadas</h3>
  <p class="cu-nota">Las ve cualquier delegación con cuenta. El nombre de la sala
  no se publica en ninguna página: vive solo en la convocatoria, porque quien lo
  tenga puede entrar en la llamada.</p>
  <div id="listareuniones"><p class="cu-nota">Cargando…</p></div>

  <div class="cu-grupo">
    <h3>Convocar una</h3>
    <form id="formreunion">
      <div class="cu-rej">
        <div class="cu-campo cu-ancho2">
          <label for="rtitulo">Asunto</label>
          <input id="rtitulo" type="text" maxlength="120" required>
        </div>
        <div class="cu-campo">
          <label for="rfecha">Día</label>
          <input id="rfecha" type="date" required>
        </div>
        <div class="cu-campo">
          <label for="rhora">Hora</label>
          <input id="rhora" type="time" required>
        </div>
        <div class="cu-campo cu-ancho2">
          <label for="rnota">Nota (opcional)</label>
          <textarea id="rnota" maxlength="500"></textarea>
        </div>
      </div>
      <div class="cu-fila">
        <button class="cu-bot" id="convocar" type="submit">Convocar</button>
      </div>
    </form>
  </div>
</div>

  <form id="ficha" class="cu-caja" hidden>
    <div class="cu-rej" id="campos"></div>
    <div class="cu-grupo">
      <h3>Solo para la Secretaría</h3>
      <p class="cu-nota">Esto no se publica en el portal.</p>
      <div id="reservados"></div>
    </div>
    <div class="cu-fila">
      <button class="cu-bot" id="guardar" type="submit">Guardar la ficha</button>
    </div>
  </form>
</div>

<script type="module">
import { arranca, aviso, enCastellano, estadoDe, vincula, estadoPedido,
         leeFicha, guardaFicha, cambiaClave, convoca, leeReuniones, retiraReunion,
         soySecretaria,
         CAMPOS, RESERVADOS } from './js/omi-cuentas.js';

const caja = document.getElementById('aviso');
let A = null;

try {
  A = await arranca();
} catch (e) {
  aviso(caja, 'Las cuentas todavía no están configuradas.', 'info');
}

if (A) {
  const { auth, F } = A;

  F.onAuthStateChanged(auth, async u => {
    if (!u || !u.emailVerified) { location.replace('entrada.html'); return; }

    let estado;
    try {
      estado = await estadoDe(u.uid);
      // Primer acceso: ahora el correo ya está confirmado, así que se puede
      // intentar la vinculación que el registro no podía hacer.
      if (!estado) estado = await vincula(u);
    } catch (e) {
      aviso(caja, enCastellano(e), 'mal'); return;
    }
    if (!estado) {
      const pedido = estadoPedido(u);
      aviso(caja, pedido
        ? 'Tu cuenta está creada y pediste representar a ' + pedido + ', pero '
          + u.email + ' no es el correo que la Secretaría tiene registrado para ese '
          + 'estado. Escribe a la Secretaría para que lo revise.'
        : 'Tu cuenta existe pero no está asociada a ningún estado. Avisa a la Secretaría.',
        'mal');
      return;
    }

    document.getElementById('nombre').textContent = estado;
    document.getElementById('quien').hidden = false;

    let datos = {};
    try { datos = await leeFicha(estado); }
    catch (e) { aviso(caja, enCastellano(e), 'mal'); return; }

    const rej = document.getElementById('campos');
    const res = document.getElementById('reservados');
    for (const [id, etiqueta, tipo] of CAMPOS) {
      const ancho = (tipo === 'area') ? ' cu-ancho2' : '';
      const control = (tipo === 'area')
        ? '<textarea id="f-' + id + '"></textarea>'
        : '<input id="f-' + id + '" type="' + (tipo === 'cifra' ? 'text' : 'text') + '"'
          + (tipo === 'cifra' ? ' inputmode="numeric" pattern="[0-9]*"' : '') + '>';
      const html = '<div class="cu-campo' + ancho + '"><label for="f-' + id + '">'
                 + etiqueta + '</label>' + control + '</div>';
      (RESERVADOS.has(id) ? res : rej).insertAdjacentHTML('beforeend', html);
      }
    for (const [id] of CAMPOS) {
      const el = document.getElementById('f-' + id);
      if (el && datos[id]) el.value = datos[id];
    }
    // Tres caras de la misma cuenta; se enseña una cada vez.
    const PANELES = { ficha: 'ficha', reuniones: 'reuniones', clave: 'formclave' };

    function muestra(cual) {
      for (const k of Object.keys(PANELES)) {
        document.getElementById(PANELES[k]).hidden = (k !== cual);
        document.getElementById('t-' + k).classList.toggle('activa', k === cual);
      }
      if (cual === 'reuniones') pintaReuniones();
    }

    async function pintaReuniones() {
      const cont = document.getElementById('listareuniones');
      let lista;
      try {
        lista = await leeReuniones();
      } catch (e) {
        cont.textContent = '';
        aviso(caja, enCastellano(e), 'mal');
        return;
      }

      cont.textContent = '';
      if (!lista.length) {
        const vacio = document.createElement('p');
        vacio.className = 'cu-nota';
        vacio.textContent = 'No hay ninguna convocada.';
        cont.appendChild(vacio);
        return;
      }

      for (const r of lista) {
        const d = document.createElement('div');
        d.className = 'cu-conv';

        const h = document.createElement('b');
        h.textContent = r.titulo;
        d.appendChild(h);

        const cuando = document.createElement('div');
        cuando.className = 'cu-nota';
        cuando.textContent = (r.cuando
            ? r.cuando.toLocaleString('es-ES', { weekday:'long', day:'numeric',
                month:'long', hour:'2-digit', minute:'2-digit' })
            : 'sin fecha') + ' · convoca ' + r.convoca;
        d.appendChild(cuando);

        if (r.nota) {
          const n = document.createElement('p');
          n.className = 'cu-nota';
          n.textContent = r.nota;
          d.appendChild(n);
        }

        const fila = document.createElement('div');
        fila.className = 'cu-fila';

        const ir = document.createElement('a');
        ir.className = 'cu-bot';
        // En el fragmento y no en la consulta: así el nombre de la sala no
        // viaja en la cabecera Referer hacia el servidor de la llamada.
        ir.href = 'reuniones.html#sala=' + encodeURIComponent(r.sala);
        ir.textContent = 'Entrar en la llamada';
        fila.appendChild(ir);

        if (r.convoca === estado) {
          const b = document.createElement('button');
          b.type = 'button';
          b.className = 'cu-enlace';
          b.textContent = 'Retirar';
          b.addEventListener('click', async () => {
            if (!confirm('¿Retirar la convocatoria «' + r.titulo + '»?')) return;
            try {
              await retiraReunion(r.id);
              aviso(caja, 'Convocatoria retirada.', 'bien');
              await pintaReuniones();
            } catch (err) { aviso(caja, enCastellano(err), 'mal'); }
          });
          fila.appendChild(b);
        }

        d.appendChild(fila);
        cont.appendChild(d);
      }
    }

    document.getElementById('formreunion').addEventListener('submit', async ev => {
      ev.preventDefault();
      const titulo = document.getElementById('rtitulo').value.trim();
      const dia    = document.getElementById('rfecha').value;
      const hora   = document.getElementById('rhora').value;
      if (!titulo || !dia || !hora) return;

      const cuando = new Date(dia + 'T' + hora);
      if (isNaN(cuando.getTime())) { aviso(caja, 'Esa fecha no se entiende.', 'mal'); return; }

      const b = document.getElementById('convocar');
      b.disabled = true;
      b.textContent = 'Convocando…';
      try {
        await convoca(estado, titulo, cuando, document.getElementById('rnota').value);
        document.getElementById('formreunion').reset();
        aviso(caja, 'Convocatoria puesta. Ya la ven las demás delegaciones.', 'bien');
        await pintaReuniones();
      } catch (e) {
        aviso(caja, enCastellano(e), 'mal');
      }
      b.disabled = false;
      b.textContent = 'Convocar';
    });

    for (const k of Object.keys(PANELES)) {
      document.getElementById('t-' + k).addEventListener('click', () => muestra(k));
    }

    muestra('ficha');

    //  La puerta de la Secretaría, solo para quien la pueda abrir. A las demás
    //  delegaciones no se les enseña: una puerta que no abre solo genera
    //  preguntas. Y quien se la invente escribiendo la dirección se encuentra
    //  la página cerrada igual, porque el permiso lo decide el servidor.
    try {
      if (await soySecretaria()) {
        const puerta = document.createElement('a');
        puerta.className = 'cu-bot cu-bot2';
        puerta.href = 'secretaria.html';
        puerta.textContent = 'Secretaría';
        document.querySelector('#quien .cu-fila').prepend(puerta);
      }
    } catch (e) { /* si no se puede saber, no se enseña y ya está */ }

    document.getElementById('ficha').addEventListener('submit', async ev => {
      ev.preventDefault();
      const b = document.getElementById('guardar');
      b.disabled = true; b.textContent = 'Guardando…'; caja.hidden = true;
      const envio = {};
      for (const [id] of CAMPOS) {
        const el = document.getElementById('f-' + id);
        if (el) envio[id] = el.value;
      }
      try {
        await guardaFicha(estado, envio);
        aviso(caja, 'Guardado. Entra en el portal en la actualización del viernes.', 'bien');
      } catch (e) {
        aviso(caja, enCastellano(e), 'mal');
      }
      b.disabled = false; b.textContent = 'Guardar la ficha';
    });

    document.getElementById('salir').addEventListener('click', async () => {
      await F.signOut(auth); location.replace('entrada.html');
    });

    // Cambiar la contraseña aquí mismo. Antes solo se mandaba un enlace por
    // correo; ahora el correo es la alternativa, no el único camino.
    const form = document.getElementById('formclave');

    document.getElementById('porcorreo').addEventListener('click', async () => {
      try {
        await F.sendPasswordResetEmail(auth, u.email);
        aviso(caja, 'Te hemos enviado un enlace a ' + u.email + ' para poner una contraseña nueva.', 'bien');
      } catch (e) { aviso(caja, enCastellano(e), 'mal'); }
    });

    form.addEventListener('submit', async ev => {
      ev.preventDefault();
      const actual = document.getElementById('actual').value;
      const nueva  = document.getElementById('nueva').value;
      const nueva2 = document.getElementById('nueva2').value;

      if (nueva !== nueva2)  { aviso(caja, 'Las dos contraseñas nuevas no coinciden.', 'mal'); return; }
      if (nueva.length < 8)  { aviso(caja, 'La contraseña necesita al menos ocho caracteres.', 'mal'); return; }
      if (nueva === actual)  { aviso(caja, 'La contraseña nueva es la misma que la de ahora.', 'mal'); return; }

      const b = document.getElementById('guardaclave');
      b.disabled = true;
      b.textContent = 'Cambiando…';
      try {
        await cambiaClave(auth, F, actual, nueva);
        form.reset();
        muestra('ficha');
        aviso(caja, 'Contraseña cambiada. La próxima vez entra con la nueva.', 'bien');
      } catch (e) {
        aviso(caja, enCastellano(e), 'mal');
      }
      b.disabled = false;
      b.textContent = 'Cambiar la contraseña';
    });
  });
}
</script>
'''

REUNIONES_CUERPO = '''
<div class="cu cu-ancho">
  <h2>Sala de reuniones</h2>
  <p class="cu-sub">Aquí se celebran las sesiones del Parlamento y las reuniones
  de la Secretaría. No hace falta instalar nada: funciona en el navegador.</p>

  <div id="aviso" class="cu-aviso" hidden></div>

  <!-- Mientras no haya entrado nadie -->
  <div id="cerrado" class="cu-caja" hidden>
    <h3 style="margin-top:0">La sala es solo para las delegaciones</h3>
    <p class="cu-nota">El nombre de la sala no se publica. Si estuviera en esta
    página, cualquiera podría entrar en una sesión del Parlamento, y por eso hay
    que identificarse primero.</p>
    <div class="cu-fila">
      <a class="cu-bot" href="entrada.html">Entrar como delegación</a>
      <a class="cu-enlace" href="registro.html">Dar de alta mi delegación</a>
    </div>
  </div>

  <!-- Con la sesión iniciada -->
  <div id="abierto" hidden>
    <div class="cu-quien">
      <div><span>Entrarás como</span><br><b id="nombre">—</b></div>
      <div class="cu-fila" style="margin:0">
        <button class="cu-bot" id="entrar" type="button">Entrar en la sala</button>
        <button class="cu-bot cu-bot2" id="colgar" type="button" hidden>Salir de la sala</button>
      </div>
    </div>
    <div id="marco" class="re-marco" hidden></div>
  </div>

  <h3 id="como">Cómo funciona</h3>
  <ul class="cu-lista">
    <li>Entras con el nombre de tu estado, no con el tuyo: en la sala aparecerás
      como <strong>tu micronación</strong>.</li>
    <li>El micrófono empieza <strong>cerrado</strong>. Lo abres cuando tengas la palabra.</li>
    <li>La sala no graba nada. Si el Parlamento quiere acta, alguien la escribe.</li>
    <li>Cabe toda la OMI a la vez, pero con {CUANTOS} delegaciones conviene turnarse.</li>
  </ul>

  <p class="cu-nota">El servicio lo presta <a href="https://jitsi.org/">Jitsi</a>, que
  es libre y gratuito. La OMI no aloja el servidor, así que si algún día esa instancia
  falla, la Secretaría puede apuntar la sala a otra sin tocar el portal.</p>
</div>

<script type="module">
import { arranca, aviso, enCastellano, estadoDe, vincula } from './js/omi-cuentas.js';

const caja    = document.getElementById('aviso');
const cerrado = document.getElementById('cerrado');
const abierto = document.getElementById('abierto');
const marco   = document.getElementById('marco');
const btnEntrar = document.getElementById('entrar');
const btnColgar = document.getElementById('colgar');

let A = null, jitsi = null, sala = null, dominio = null, miEstado = null;

try {
  A = await arranca();
} catch (e) {
  cerrado.hidden = false;
  aviso(caja, 'Las cuentas todavía no están configuradas, así que la sala no puede abrirse.', 'info');
}

if (A) {
  const { auth, db, F } = A;

  F.onAuthStateChanged(auth, async u => {
    if (!u || !u.emailVerified) { cerrado.hidden = false; return; }

    try {
      miEstado = await estadoDe(u.uid) || await vincula(u);
    } catch (e) { miEstado = null; }

    if (!miEstado) {
      cerrado.hidden = false;
      aviso(caja, 'Tu cuenta no está asociada a ningún estado todavía, así que no '
        + 'puede entrar en la sala. Escribe a la Secretaría.', 'mal');
      return;
    }

    // El nombre de la sala vive en Firestore, no aquí: así solo lo conocen las
    // delegaciones registradas, y cambiarlo no exige volver a publicar el portal.
    let cfg = null;
    try {
      const d = await F.getDoc(F.doc(db, 'config', 'reunion'));
      if (d.exists()) cfg = d.data();
    } catch (e) { /* lo tratamos abajo */ }

    if (!cfg || !cfg.sala) {
      abierto.hidden = false;
      document.getElementById('nombre').textContent = miEstado;
      btnEntrar.disabled = true;
      aviso(caja, 'La Secretaría no ha abierto ninguna sala todavía.', 'info');
      return;
    }

    dominio = cfg.dominio || 'meet.jit.si';

    //  Si se llega desde una convocatoria del panel, la sala viene en el
    //  fragmento de la dirección. Va en el fragmento y no en la consulta
    //  porque el fragmento no se manda al servidor ni viaja en el Referer.
    //  Se acepta solo si tiene la forma de una sala nuestra: el fragmento
    //  lo escribe cualquiera, así que no vale fiarse de él sin mirarlo.
    const pedida = new URLSearchParams(location.hash.slice(1)).get('sala');
    sala = (pedida && /^[a-z0-9-]{8,60}$/.test(pedida)) ? pedida : cfg.sala;

    if (pedida && sala !== pedida) {
      aviso(caja, 'Esa convocatoria no trae una sala válida; te llevamos a la del Parlamento.', 'info');
    }
    document.getElementById('nombre').textContent = miEstado;
    abierto.hidden = false;
  });

  btnEntrar.addEventListener('click', async () => {
    btnEntrar.disabled = true;
    btnEntrar.textContent = 'Abriendo…';
    caja.hidden = true;
    try {
      await cargaJitsi(dominio);
    } catch (e) {
      btnEntrar.disabled = false;
      btnEntrar.textContent = 'Entrar en la sala';
      aviso(caja, 'No se ha podido contactar con ' + dominio + '. El servicio puede '
        + 'estar caído; inténtalo en unos minutos. El portal está bien.', 'mal');
      return;
    }

    marco.hidden = false;
    jitsi = new window.JitsiMeetExternalAPI(dominio, {
      roomName: sala,
      parentNode: marco,
      userInfo: { displayName: miEstado },
      configOverwrite: {
        startWithAudioMuted: true,      // nadie entra pisando a quien habla
        startWithVideoMuted: false,
        prejoinPageEnabled: true,
        disableDeepLinking: true        // que no empuje a instalar la aplicación
      },
      interfaceConfigOverwrite: {
        SHOW_JITSI_WATERMARK: false,
        DEFAULT_BACKGROUND: '#1c1915'
      }
    });

    jitsi.addListener('videoConferenceLeft', cerrar);
    jitsi.addListener('readyToClose', cerrar);
    btnEntrar.hidden = true;
    btnColgar.hidden = false;
  });

  btnColgar.addEventListener('click', () => {
    if (jitsi) jitsi.executeCommand('hangup');
    cerrar();
  });
}

function cerrar() {
  if (jitsi) { jitsi.dispose(); jitsi = null; }
  marco.hidden = true;
  marco.innerHTML = '';
  btnColgar.hidden = true;
  btnEntrar.hidden = false;
  btnEntrar.disabled = false;
  btnEntrar.textContent = 'Entrar en la sala';
}

// Jitsi se carga solo cuando hace falta: si el servicio está caído, la página
// sigue funcionando y lo dice, en vez de quedarse con un hueco en blanco.
function cargaJitsi(dom) {
  if (window.JitsiMeetExternalAPI) return Promise.resolve();
  return new Promise((ok, mal) => {
    const s = document.createElement('script');
    s.src = 'https://' + dom + '/external_api.js';
    s.onload = () => window.JitsiMeetExternalAPI ? ok() : mal(new Error('sin API'));
    s.onerror = () => mal(new Error('no carga'));
    setTimeout(() => mal(new Error('tarda demasiado')), 15000);
    document.head.appendChild(s);
  });
}

window.addEventListener('beforeunload', () => { if (jitsi) jitsi.dispose(); });
</script>
'''

REDACCION_CUERPO = '''
<div class="cu cu-ancho">
  <h2>Redacción de La Voz de Iberia</h2>
  <p class="cu-sub">Lo que guardes aquí sale <strong>en cuanto lo guardes</strong>.
  No espera al viernes: esto es el periódico, no la ficha de un estado.</p>

  <div id="quien" class="cu-quien" hidden>
    <div><span>Firmando como</span><br><b id="nombre">—</b></div>
    <div class="cu-fila" style="margin:0">
      <a class="cu-bot cu-bot2" href="voz.html" target="_blank" rel="noopener">Ver el periódico</a>
      <button class="cu-bot cu-bot2" id="salir" type="button">Salir</button>
    </div>
  </div>

  <div id="aviso" class="cu-aviso" hidden></div>

  <div id="cerrado" class="cu-caja" hidden>
    <h3 style="margin-top:0">Esto es para la redacción</h3>
    <p class="cu-nota">Publicar en el portal no es lo mismo que rellenar la ficha de
    un estado, así que hace falta una cuenta con permiso de redacción. Si crees que
    deberías tenerlo, habla con la Secretaría.</p>
    <div class="cu-fila"><a class="cu-bot" href="entrada.html">Entrar</a></div>
  </div>

  <form id="redac" class="cu-caja" hidden>
    <div class="cu-rej">
      <div class="cu-campo"><label for="numero">Número</label>
        <input id="numero" type="text" inputmode="numeric"></div>
      <div class="cu-campo"><label for="fecha">Fecha</label>
        <input id="fecha" type="text" placeholder="Viernes 2 de enero de 2027"></div>
    </div>
    <div class="cu-campo"><label for="lema">Lema de cabecera</label>
      <input id="lema" type="text"></div>

    <div class="cu-grupo">
      <h3>En portada</h3>
      <div class="cu-campo"><label for="p_ante">Antetítulo</label><input id="p_ante" type="text"></div>
      <div class="cu-campo"><label for="p_tit">Titular</label><input id="p_tit" type="text"></div>
      <div class="cu-campo"><label for="p_ent">Entradilla</label><textarea id="p_ent"></textarea></div>
      <div class="cu-rej">
        <div class="cu-campo"><label for="p_fir">Firma</label><input id="p_fir" type="text"></div>
        <div class="cu-campo"><label for="p_lug">Lugar</label><input id="p_lug" type="text"></div>
      </div>
      <div class="cu-campo"><label for="p_cue">Cuerpo</label>
        <textarea id="p_cue" rows="8"></textarea>
        <small>Un párrafo por línea en blanco entre medias.</small></div>
    </div>

    <div class="cu-grupo"><h3>Segunda noticia</h3><div id="s0"></div></div>
    <div class="cu-grupo"><h3>Tercera noticia</h3><div id="s1"></div></div>

    <div class="cu-grupo">
      <h3>Columna de opinión</h3>
      <div class="cu-campo"><label for="c_tit">Titular</label><input id="c_tit" type="text"></div>
      <div class="cu-campo"><label for="c_fir">Firma</label><input id="c_fir" type="text"></div>
      <div class="cu-campo"><label for="c_cue">Cuerpo</label><textarea id="c_cue" rows="6"></textarea></div>
    </div>

    <div class="cu-grupo"><h3>Breves</h3><div id="breves"></div></div>

    <div class="cu-grupo">
      <h3>Recuadro lateral</h3>
      <div class="cu-campo"><label for="r_tit">Título</label><input id="r_tit" type="text"></div>
      <div class="cu-campo"><label for="r_lin">Líneas</label>
        <textarea id="r_lin" rows="5"></textarea><small>Una por línea.</small></div>
    </div>

    <div class="cu-fila">
      <button class="cu-bot" id="guardar" type="submit">Publicar el número</button>
    </div>
  </form>
</div>

<script type="module">
import { arranca, aviso, enCastellano } from './js/omi-cuentas.js';

const caja    = document.getElementById('aviso');
const cerrado = document.getElementById('cerrado');
const form    = document.getElementById('redac');
const quien   = document.getElementById('quien');
const v = id => document.getElementById(id);

// Las dos noticias secundarias y los tres breves son iguales: se montan solos.
for (const i of [0, 1]) {
  v('s' + i).innerHTML =
    '<div class="cu-campo"><label>Sección</label><input id="s' + i + '_sec" type="text"></div>'
  + '<div class="cu-campo"><label>Titular</label><input id="s' + i + '_tit" type="text"></div>'
  + '<div class="cu-campo"><label>Entradilla</label><textarea id="s' + i + '_ent"></textarea></div>'
  + '<div class="cu-campo"><label>Firma</label><input id="s' + i + '_fir" type="text"></div>'
  + '<div class="cu-campo"><label>Cuerpo</label><textarea id="s' + i + '_cue" rows="6"></textarea></div>';
}
v('breves').innerHTML = [0, 1, 2].map(i =>
    '<div class="cu-campo"><label>Breve ' + (i + 1) + ' · titular</label>'
  + '<input id="b' + i + '_tit" type="text"></div>'
  + '<div class="cu-campo"><label>Breve ' + (i + 1) + ' · texto</label>'
  + '<textarea id="b' + i + '_txt"></textarea></div>').join('');

const trozos = t => (t || '').split(/\\n\\s*\\n/).map(x => x.trim()).filter(Boolean);
const lineas = t => (t || '').split('\\n').map(x => x.trim()).filter(Boolean);

let A = null;
try { A = await arranca(); }
catch (e) { cerrado.hidden = false; aviso(caja, 'Las cuentas no están configuradas.', 'info'); }

if (A) {
  const { auth, db, F } = A;

  F.onAuthStateChanged(auth, async u => {
    if (!u || !u.emailVerified) { cerrado.hidden = false; return; }

    let perfil = null;
    try { perfil = (await F.getDoc(F.doc(db, 'usuarios', u.uid))).data(); }
    catch (e) { perfil = null; }

    // Primera vez que entra la redacción: si la Secretaría registró este
    // correo en `redactores`, la cuenta se pone el permiso sola. Lo decide el
    // servidor; desde aquí solo se intenta. Así dar de alta a un redactor es
    // crear la cuenta y nada más.
    if (!perfil) {
      try {
        await F.setDoc(F.doc(db, 'usuarios', u.uid),
                       { correo: u.email, redaccion: true, alta: F.serverTimestamp() });
        perfil = (await F.getDoc(F.doc(db, 'usuarios', u.uid))).data();
      } catch (e) { perfil = null; }
    }

    if (!perfil || perfil.redaccion !== true) {
      cerrado.hidden = false;
      aviso(caja, 'Tu cuenta no tiene permiso de redacción.', 'mal');
      return;
    }

    v('nombre').textContent = perfil.firmado || u.email;
    quien.hidden = false;
    form.hidden = false;

    // Trae el número que esté publicado, para corregirlo en vez de empezar de cero.
    try {
      const d = await F.getDoc(F.doc(db, 'voz', 'actual'));
      if (d.exists()) carga(d.data());
    } catch (e) { /* número nuevo */ }
  });

  v('salir').addEventListener('click', () => F.signOut(auth).then(() => location.reload()));

  form.addEventListener('submit', async ev => {
    ev.preventDefault();
    caja.hidden = true;
    const btn = v('guardar');
    btn.disabled = true; btn.textContent = 'Publicando…';

    const n = parseInt(v('numero').value, 10);
    const datos = {
      numero: isNaN(n) ? 1 : n,
      fecha: v('fecha').value.trim(),
      lema:  v('lema').value.trim(),
      portada: {
        antetitulo: v('p_ante').value.trim(), titular: v('p_tit').value.trim(),
        entradilla: v('p_ent').value.trim(),  firma:   v('p_fir').value.trim(),
        lugar: v('p_lug').value.trim(),       cuerpo:  trozos(v('p_cue').value)
      },
      secundarias: [0, 1].map(i => ({
        seccion: v('s'+i+'_sec').value.trim(), titular: v('s'+i+'_tit').value.trim(),
        entradilla: v('s'+i+'_ent').value.trim(), firma: v('s'+i+'_fir').value.trim(),
        cuerpo: trozos(v('s'+i+'_cue').value)
      })),
      columna: {
        seccion: 'Opinión', titular: v('c_tit').value.trim(),
        firma: v('c_fir').value.trim(), cuerpo: trozos(v('c_cue').value)
      },
      breves: [0, 1, 2].map(i => ({
        titular: v('b'+i+'_tit').value.trim(), texto: v('b'+i+'_txt').value.trim()
      })),
      recuadro: { titulo: v('r_tit').value.trim(), lineas: lineas(v('r_lin').value) },
      actualizado: F.serverTimestamp()
    };

    try {
      await F.setDoc(F.doc(db, 'voz', 'actual'), datos);
      aviso(caja, 'Número ' + datos.numero + ' publicado. Ya se ve en La Voz.', 'bien');
    } catch (e) {
      aviso(caja, enCastellano(e), 'mal');
    }
    btn.disabled = false; btn.textContent = 'Publicar el número';
  });
}

function carga(d) {
  const p = d.portada || {}, c = d.columna || {}, r = d.recuadro || {};
  v('numero').value = d.numero == null ? '' : d.numero;
  v('fecha').value = d.fecha || ''; v('lema').value = d.lema || '';
  v('p_ante').value = p.antetitulo || ''; v('p_tit').value = p.titular || '';
  v('p_ent').value = p.entradilla || ''; v('p_fir').value = p.firma || '';
  v('p_lug').value = p.lugar || ''; v('p_cue').value = (p.cuerpo || []).join('\\n\\n');
  (d.secundarias || []).forEach((s, i) => {
    if (i > 1) return;
    v('s'+i+'_sec').value = s.seccion || ''; v('s'+i+'_tit').value = s.titular || '';
    v('s'+i+'_ent').value = s.entradilla || ''; v('s'+i+'_fir').value = s.firma || '';
    v('s'+i+'_cue').value = (s.cuerpo || []).join('\\n\\n');
  });
  v('c_tit').value = c.titular || ''; v('c_fir').value = c.firma || '';
  v('c_cue').value = (c.cuerpo || []).join('\\n\\n');
  (d.breves || []).forEach((b, i) => {
    if (i > 2) return;
    v('b'+i+'_tit').value = b.titular || ''; v('b'+i+'_txt').value = b.texto || '';
  });
  v('r_tit').value = r.titulo || ''; v('r_lin').value = (r.lineas || []).join('\\n');
}
</script>
'''

SECRETARIA_CUERPO = '''
<div class="cu cu-ancho">
  <h2>Secretaría</h2>
  <p class="cu-sub">Lo que la Secretaría necesita a mano, y el alta de las
  delegaciones. Esta página no aparece en el menú: se llega por su dirección.</p>

  <div id="aviso" class="cu-aviso" hidden></div>

  <div id="cerrado" class="cu-caja" hidden>
    <h3>Esta página no es para tu cuenta</h3>
    <p class="cu-nota">Solo la abre quien esté dado de alta como Secretaría. Si crees
    que deberías estarlo, díselo a quien administre el portal.</p>
    <div class="cu-fila"><a class="cu-enlace" href="panel.html">Ir a la ficha de mi estado</a></div>
  </div>

  <div id="obra" hidden>
    <div class="cu-quien">
      <div><span>Secretaría</span><br><b id="quiensoy">—</b></div>
      <div class="cu-fila" style="margin:0">
        <a class="cu-bot cu-bot2" href="panel.html">Mi ficha</a>
        <button class="cu-bot cu-bot2" id="salir" type="button">Salir</button>
      </div>
    </div>

    <div class="cu-caja">
      <h3>Atajos</h3>
      <ul class="cu-lista">
        <li><a href="redaccion.html">Redacción de La Voz</a> — escribir el número siguiente.</li>
        <li><a href="reuniones.html">Sala de reuniones</a> — las sesiones del Parlamento.</li>
        <li><a href="panel.html">Reuniones convocadas</a> — las que han puesto las delegaciones.</li>
        <li><a href="ficha.html">Ficha de un estado</a> — el formulario abierto, sin cuenta.</li>
        <li><a href="adhesion.html">Adhesión</a> — lo que ven los candidatos.</li>
      </ul>
    </div>

    <div class="cu-caja">
      <h3>Las delegaciones</h3>
      <p class="cu-nota" id="resumen">Cargando…</p>
      <div class="scrollx">
        <table class="tabla">
          <thead><tr><th>Estado</th><th>Invitación</th><th>Cuenta</th><th>Ficha</th><th></th></tr></thead>
          <tbody id="filas"></tbody>
        </table>
      </div>
    </div>

    <form id="alta" class="cu-caja">
      <h3>Dar de alta una delegación</h3>
      <p class="cu-nota">Con esto, esa dirección y solo esa puede reclamar ese estado al
      registrarse. Si ya había una, se sustituye.</p>
      <div class="cu-campo">
        <label for="estado">Estado</label>
        <select id="estado" required>
          <option value="">Elige el estado…</option>
''' + chr(10).join('          <option value="' + e(m[0]) + '">' + e(m[0]) + '</option>'
                     for m in MIEMBROS) + '''
        </select>
      </div>
      <div class="cu-campo">
        <label for="correo">Correo de la delegación</label>
        <input id="correo" type="email" autocomplete="off" required>
        <small>Tal y como te lo hayan escrito. Si baila una letra, no podrán registrarse.</small>
      </div>
      <div class="cu-fila">
        <button class="cu-bot" id="btn" type="submit">Dar de alta</button>
      </div>
    </form>
  </div>
</div>

<script type="module">
import { arranca, aviso, enCastellano, soySecretaria, leeInvitaciones,
         leeAltas, leeFichasPuestas, altaInvitacion, bajaInvitacion } from './js/omi-cuentas.js';

const ESTADOS = ''' + repr([m[0] for m in MIEMBROS]).replace("\'", '"') + ''';

const caja = document.getElementById('aviso');
let A = null;

try {
  A = await arranca();
} catch (e) {
  aviso(caja, 'Las cuentas todavía no están configuradas.', 'info');
}

if (A) {
  const { auth, F } = A;

  F.onAuthStateChanged(auth, async u => {
    if (!u || !u.emailVerified) { location.replace('entrada.html'); return; }

    // El permiso lo decide el servidor, no esta página: se comprueba
    // intentando leer las invitaciones. Quien no sea Secretaría recibe un
    // permission-denied por mucho que trastee el navegador.
    let puede = false;
    try {
      puede = await soySecretaria();
    } catch (e) {
      aviso(caja, enCastellano(e), 'mal');
      return;
    }

    if (!puede) { document.getElementById('cerrado').hidden = false; return; }

    document.getElementById('obra').hidden = false;
    document.getElementById('quiensoy').textContent = u.email;

    document.getElementById('salir').addEventListener('click', async () => {
      await F.signOut(auth);
      location.replace('entrada.html');
    });

    async function pinta() {
      const [inv, altas, fichas] = await Promise.all([
        leeInvitaciones(), leeAltas(), leeFichasPuestas(),
      ]);

      const cuerpo = document.getElementById('filas');
      cuerpo.textContent = '';
      let conInv = 0, conCuenta = 0, conFicha = 0;

      for (const nombre of ESTADOS) {
        const correo = inv.get(nombre);
        const cuenta = altas.has(nombre);
        const ficha  = fichas.has(nombre);
        if (correo) conInv++;
        if (cuenta) conCuenta++;
        if (ficha)  conFicha++;

        const tr = document.createElement('tr');

        const td1 = document.createElement('td');
        td1.innerHTML = '<b></b>';
        td1.firstChild.textContent = nombre;
        tr.appendChild(td1);

        const td2 = document.createElement('td');
        td2.textContent = correo || '— falta';
        tr.appendChild(td2);

        const td3 = document.createElement('td');
        td3.textContent = cuenta ? 'sí' : 'no';
        tr.appendChild(td3);

        const td4 = document.createElement('td');
        td4.textContent = ficha ? 'sí' : 'no';
        tr.appendChild(td4);

        const td5 = document.createElement('td');
        if (correo) {
          const b = document.createElement('button');
          b.type = 'button';
          b.className = 'cu-enlace';
          b.textContent = 'Quitar';
          b.addEventListener('click', async () => {
            if (!confirm('¿Quitar la invitación de ' + nombre + '?')) return;
            try {
              await bajaInvitacion(nombre);
              aviso(caja, 'Invitación de ' + nombre + ' retirada.', 'bien');
              await pinta();
            } catch (err) { aviso(caja, enCastellano(err), 'mal'); }
          });
          td5.appendChild(b);
        }
        tr.appendChild(td5);

        cuerpo.appendChild(tr);
      }

      document.getElementById('resumen').textContent =
        ESTADOS.length + ' estados · ' + conInv + ' con invitación · '
        + conCuenta + ' con cuenta · ' + conFicha + ' con ficha enviada';
    }

    try {
      await pinta();
    } catch (e) {
      aviso(caja, enCastellano(e), 'mal');
    }

    document.getElementById('alta').addEventListener('submit', async ev => {
      ev.preventDefault();
      const estado = document.getElementById('estado').value;
      const correo = document.getElementById('correo').value.trim();
      if (!estado || !correo) return;

      const btn = document.getElementById('btn');
      btn.disabled = true;
      btn.textContent = 'Dando de alta…';
      try {
        await altaInvitacion(estado, correo);
        document.getElementById('alta').reset();
        aviso(caja, estado + ' puede registrarse ya con ' + correo + '.', 'bien');
        await pinta();
      } catch (e) {
        aviso(caja, enCastellano(e), 'mal');
      }
      btn.disabled = false;
      btn.textContent = 'Dar de alta';
    });
  });
}
</script>
'''

PAGINAS = [
 ('index.html','Organización de Micronaciones Ibéricas · Portal oficial',
  'Portal oficial de la Organización de Micronaciones Ibéricas: ' + CUANTOS + ' estados, seis lenguas y un parlamento común desde 2025.', portada, True),
 ('la-omi.html','La OMI · Organización de Micronaciones Ibéricas',
  'Qué es la Organización de Micronaciones Ibéricas: objeto, origen, símbolos y régimen lingüístico.', la_omi, False),
 ('estados.html','Estados miembros · Organización de Micronaciones Ibéricas',
  f'Los {CUANTOS} estados miembros de la OMI, más observadores, asociados, candidatos y antiguos miembros.', estados, False),
 ('parlamento.html','Parlamento · Organización de Micronaciones Ibéricas',
  'El Parlamento de la OMI: composición, reparto de escaños y series históricas de la Presidencia, la Vicepresidencia y la Secretaría.', parlamento, False),
 ('cronica.html','Crónica · Organización de Micronaciones Ibéricas',
  'Comunicados del Parlamento, de la Presidencia y de los estados miembros de la OMI.', cronica, False),
 ('historia.html','Historia · Organización de Micronaciones Ibéricas',
  'Historia de la Organización de Micronaciones Ibéricas desde la Unión Ibérica de 2007 hasta hoy.', historia, False),
 ('adhesion.html','Adhesión · Organización de Micronaciones Ibéricas',
  'Cómo adherirse a la Organización de Micronaciones Ibéricas: requisitos, proceso y estatutos de observador y asociado.', adhesion, False),
 ('voz.html','La Voz de Iberia · Periódico de la OMI',
  'Periódico de la Organización de Micronaciones Ibéricas. Se publica los viernes.',
  VOZ_CUERPO, False),
 ('entrada.html','Acceso de delegaciones · Organización de Micronaciones Ibéricas',
  'Acceso para las delegaciones de los estados miembros de la OMI.',
  ENTRADA_CUERPO, False),
 ('redaccion.html','Redacción de La Voz · Organización de Micronaciones Ibéricas',
  'Publicación de los números de La Voz de Iberia.',
  REDACCION_CUERPO, False),
 ('reuniones.html','Sala de reuniones · Organización de Micronaciones Ibéricas',
  'Sala de videollamada del Parlamento y la Secretaría de la OMI.',
  REUNIONES_CUERPO, False),
 ('registro.html','Dar de alta tu delegación · Organización de Micronaciones Ibéricas',
  'Alta de la cuenta de un estado miembro de la OMI.',
  REGISTRO_CUERPO, False),
 ('secretaria.html','Secretaría · Organización de Micronaciones Ibéricas',
  'Panel de la Secretaría: alta de delegaciones y estado del registro.',
  SECRETARIA_CUERPO, False),
 ('panel.html','Ficha de tu estado · Organización de Micronaciones Ibéricas',
  'Panel de la delegación para completar la ficha de su estado.',
  PANEL_CUERPO, False),
 ('ficha.html','Completar la ficha de un estado · Organización de Micronaciones Ibéricas',
  'Formulario para que las delegaciones de los estados miembros completen o corrijan los datos de su ficha en el portal de la OMI.', ficha_form, False),
]

if __name__ == '__main__':
    for archivo, titulo, desc, cuerpo, portada_flag in PAGINAS:
        pathlib.Path(archivo).write_text(shell(archivo, titulo, desc, cuerpo, portada_flag), encoding='utf-8')
        print(f'  {archivo:26} {len(pathlib.Path(archivo).read_text(encoding="utf-8")):7,} bytes')
    for m in MIEMBROS:
        archivo, titulo, desc, cuerpo = pagina_estado(m)
        pathlib.Path(archivo).write_text(
            shell(archivo, titulo, desc, cuerpo, False, activo='estados.html'), encoding='utf-8')
        print(f'  {archivo:26} {len(pathlib.Path(archivo).read_text(encoding="utf-8")):7,} bytes')
    print(f'\n{len(PAGINAS)} generales + {len(MIEMBROS)} de estado = {len(PAGINAS)+len(MIEMBROS)} páginas.')
