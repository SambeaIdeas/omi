#!/usr/bin/env python3
"""Trae a datos/delegaciones.json lo que las delegaciones han guardado en Firestore.

NO publica nada por su cuenta: escribe el archivo y el flujo de los viernes abre
una pull request para que la Secretaría la mire. Igual que el circuito de fichas
por issue, donde hace falta la etiqueta «aprobado».

    python3 _sincronizar.py              # enseña lo que cambiaría
    python3 _sincronizar.py --aplicar    # lo escribe

Credenciales: la variable GOOGLE_APPLICATION_CREDENTIALS apunta al archivo de la
cuenta de servicio. Esa clave SÍ es secreta: va en los secretos del repositorio y
no se escribe nunca aquí.
"""
import json, os, pathlib, sys

RAIZ = pathlib.Path(__file__).parent
DESTINO = RAIZ / 'datos' / 'delegaciones.json'

# Lo mismo que _importar.py: la fecha de ingreso la fija el Parlamento, no la
# delegación, y el contacto y las notas no se publican.
PUBLICABLES = {'oficial','capital','region','diputados','lenguas','diputado',
               'jefe','gobierno','lema','fundacion','moneda','habitantes','norma',
               'territorios','patrona','deporte','web'}

TOPES = {'region':300, 'territorios':300, 'lenguas':120, 'diputado':120,
         'oficial':90, 'capital':90, 'jefe':90, 'lema':120, 'web':120}


def valida(campo, valor):
    v = (valor or '').strip()
    if not v:
        return None, None
    if campo == 'diputados':
        if not v.isdigit() or int(v) > 20:
            return None, f'diputados="{v}" no es un número de 0 a 20'
        return str(int(v)), None
    if campo == 'habitantes':
        if not v.isdigit():
            return None, f'habitantes="{v}" no es un número'
        return str(int(v)), None
    tope = TOPES.get(campo, 200)
    if len(v) > tope:
        return v[:tope].rstrip() + '…', f'{campo} recortado a {tope} caracteres'
    return v, None


def de_firestore():
    try:
        from google.cloud import firestore
    except ImportError:
        sys.exit('Falta google-cloud-firestore. pip install google-cloud-firestore')
    if not os.environ.get('GOOGLE_APPLICATION_CREDENTIALS'):
        sys.exit('Falta GOOGLE_APPLICATION_CREDENTIALS.')
    cli = firestore.Client()
    return {d.id: d.to_dict() for d in cli.collection('fichas').stream()}


def main():
    aplicar = '--aplicar' in sys.argv
    remoto = de_firestore()
    actual = json.loads(DESTINO.read_text(encoding='utf-8')) if DESTINO.exists() else {}

    cambios, avisos = [], []
    for estado in sorted(remoto):
        campos = remoto[estado] or {}
        antes = actual.get(estado, {})
        nuevo = dict(antes)
        for k, v in campos.items():
            if k not in PUBLICABLES:
                continue
            limpio, aviso = valida(k, v)
            if aviso:
                avisos.append(f'{estado}: {aviso}')
            if limpio is None:
                continue
            if antes.get(k) != limpio:
                cambios.append(f'{estado} · {k}: {antes.get(k, "—")!r} → {limpio!r}')
                nuevo[k] = limpio
        sello = campos.get('actualizado')
        if sello is not None:
            nuevo['recibido'] = str(sello)[:10]
        if nuevo != antes:
            actual[estado] = nuevo

    if not cambios:
        print('Nada nuevo en Firestore.')
        return 0

    print(f'{len(cambios)} cambios:')
    for c in cambios:
        print('  ' + c)
    if avisos:
        print('\nAvisos:')
        for a in avisos:
            print('  ' + a)

    if aplicar:
        DESTINO.write_text(json.dumps(actual, ensure_ascii=False, indent=2) + '\n',
                           encoding='utf-8')
        print(f'\nEscrito {DESTINO.name}.')
    else:
        print('\n(simulacro: no se ha escrito nada; usa --aplicar)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
