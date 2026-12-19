#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mete en el sitio los envíos del formulario de ficha.

    python3 _importar.py envios.csv            ver qué cambiaría, sin tocar nada
    python3 _importar.py envios.csv --aplicar  aplicarlo y regenerar el sitio

El CSV es el que descarga Netlify en Forms › ficha › Download CSV.
También acepta el JSON de la API de Netlify.

Regla: lo que manda una delegación gana sobre lo que haya. Un campo vacío no
borra nada. Si un estado envía dos veces, vale el último.
"""
import csv, json, pathlib, subprocess, sys, unicodedata
from datetime import date

AQUI = pathlib.Path(__file__).parent
DESTINO = AQUI / 'datos' / 'delegaciones.json'

# Claves que se guardan tal cual. 'contacto' y 'notas' NO: son para la Secretaría,
# no para publicar.
# 'ingreso' NO está: la fecha de admisión la fija el Parlamento, no la delegación.
PUBLICABLES = {'oficial','capital','region','diputados','lenguas','diputado',
               'jefe','gobierno','lema','fundacion','moneda','habitantes','norma',
               'territorios','patrona','deporte','web'}
PRIVADAS = {'contacto','notas'}


def valida(campo, valor):
    """Devuelve (valor_bueno, motivo_del_rechazo). Los numéricos tienen que serlo:
    'diputados' entra en la suma de escaños del Parlamento."""
    if campo == 'diputados':
        if not valor.isdigit() or int(valor) > 20:
            return None, f'diputados="{valor}" no es un número de 0 a 20'
        return str(int(valor)), None
    if campo == 'habitantes':
        if not valor.isdigit():
            return None, f'habitantes="{valor}" no es un número'
        return str(int(valor)), None
    if len(valor) > 200:
        return valor[:200].rstrip() + '…', None
    return valor, None


def clave(s):
    return unicodedata.normalize('NFKD', s or '').encode('ascii','ignore').decode().lower().strip()


def _mapa_etiquetas():
    """Etiqueta visible del formulario de incidencia → clave del JSON."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('c', AQUI / '_construir.py')
    m = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, ['x']
    try:
        spec.loader.exec_module(m)
    finally:
        sys.argv = argv
    mapa = {clave(et): k for k, et, _, _ in m.CAMPOS_FICHA}
    mapa[clave('Estado')] = 'estado'
    mapa[clave('Cualquier otra cosa')] = 'notas'
    return mapa


def leer_incidencia(txt):
    """Cuerpo de una incidencia de GitHub: '### Etiqueta' y debajo el valor."""
    mapa = _mapa_etiquetas()
    campos, etiqueta, buffer = {}, None, []

    def cerrar():
        if etiqueta is None:
            return
        valor = '\n'.join(buffer).strip()
        # GitHub escribe _No response_ cuando se deja en blanco
        if valor and valor != '_No response_':
            k = mapa.get(clave(etiqueta))
            if k:
                campos[k] = valor

    for linea in txt.splitlines():
        if linea.startswith('### '):
            cerrar()
            etiqueta, buffer = linea[4:].strip(), []
        elif etiqueta is not None:
            buffer.append(linea)
    cerrar()
    return [campos] if campos else []


def leer_envios(ruta):
    txt = pathlib.Path(ruta).read_text(encoding='utf-8-sig')
    if '### ' in txt and not txt.lstrip().startswith(('[','{')):
        return leer_incidencia(txt)
    if txt.lstrip().startswith(('[','{')):
        crudo = json.loads(txt)
        if isinstance(crudo, dict):
            crudo = crudo.get('submissions') or crudo.get('data') or [crudo]
        return [r.get('data', r) for r in crudo]
    return list(csv.DictReader(txt.splitlines()))


def estados_del_sitio():
    """Los nombres válidos, leídos del propio generador."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('c', AQUI / '_construir.py')
    m = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, ['x']
    try:
        spec.loader.exec_module(m)
    finally:
        sys.argv = argv
    return [x[0] for x in m.MIEMBROS]


def main():
    if len(sys.argv) < 2:
        print(__doc__); return 1
    ruta = sys.argv[1]
    aplicar = '--aplicar' in sys.argv

    validos = estados_del_sitio()
    indice = {clave(v): v for v in validos}
    actual = json.loads(DESTINO.read_text(encoding='utf-8')) if DESTINO.exists() else {}

    envios = leer_envios(ruta)
    print(f'  {len(envios)} envío(s) en {ruta}\n')
    if not envios:
        print('  No se reconoció ningún campo. ¿Formato correcto?')

    cambios, rechazados = {}, []
    for env in envios:
        bruto = (env.get('estado') or '').strip()
        nombre = indice.get(clave(bruto))
        if not nombre:
            rechazados.append((bruto or '(sin estado)', 'no es un estado miembro'))
            continue
        if (env.get('bot-field') or '').strip():
            rechazados.append((bruto, 'trampa antispam rellenada'))
            continue
        datos = {}
        for k, v in env.items():
            if k not in PUBLICABLES or not (v or '').strip():
                continue
            bueno, motivo = valida(k, v.strip())
            if motivo:
                rechazados.append((nombre, motivo))
            else:
                datos[k] = bueno
        if not datos:
            rechazados.append((nombre, 'no traía ningún campo publicable'))
            continue
        cambios.setdefault(nombre, {}).update(datos)   # el último envío manda

    for nombre, datos in sorted(cambios.items()):
        antes = {k: v for k, v in actual.get(nombre, {}).items() if k != 'recibido'}
        print(f'  {nombre}')
        for k, v in sorted(datos.items()):
            vieja = antes.get(k)
            if vieja == v:
                print(f'      {k:12} = {v[:58]}   (igual, sin cambio)')
            elif vieja:
                print(f'    ~ {k:12} : {vieja[:52]}')
                print(f'      {"":12} → {v[:52]}')
            else:
                print(f'    + {k:12} = {v[:58]}')
        print()

    for quien, por in rechazados:
        print(f'  DESCARTADO  {quien}: {por}')
    if rechazados:
        print()

    if not cambios:
        print('  Nada que aplicar.'); return 0

    if not aplicar:
        print('  Esto es una previsualización. Para aplicarlo:')
        print(f'      python3 _importar.py {ruta} --aplicar')
        return 0

    hoy = date.today().isoformat()
    for nombre, datos in cambios.items():
        ficha = actual.setdefault(nombre, {})
        ficha.update(datos)
        ficha['recibido'] = hoy
    DESTINO.write_text(json.dumps(actual, ensure_ascii=False, indent=2) + '\n',
                       encoding='utf-8')
    print(f'  Guardado en {DESTINO.relative_to(AQUI)}')
    r = subprocess.run([sys.executable, str(AQUI / '_construir.py')],
                       cwd=AQUI, capture_output=True, text=True)
    print('  ' + (r.stdout.strip().splitlines() or ['sin salida'])[-1])
    return 0 if r.returncode == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
