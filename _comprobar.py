#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprueba que el sitio generado está sano. Devuelve 1 si algo falla.

    python3 _comprobar.py

Mira: HTML bien cerrado, enlaces y anclas internas, imágenes, y que la suma de
escaños del Parlamento cuadre con las fichas.
"""
import glob, html.parser, os, pathlib, re, sys

AQUI = pathlib.Path(__file__).parent
VACIOS = {'meta','link','br','img','input','hr','use','circle','rect','path','polygon','source'}


class Pag(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.enlaces, self.pila, self.sobran = set(), [], [], []

    def handle_starttag(self, t, attrs):
        d = dict(attrs)
        if 'id' in d:
            self.ids.add(d['id'])
        if t in ('a', 'link') and 'href' in d:
            self.enlaces.append(d['href'])
        if t == 'img' and 'src' in d:
            self.enlaces.append(d['src'])
        if t not in VACIOS:
            self.pila.append(t)

    def handle_endtag(self, t):
        if t in VACIOS:
            return
        if self.pila and self.pila[-1] == t:
            self.pila.pop()
        elif t in self.pila:
            while self.pila and self.pila.pop() != t:
                pass
        else:
            self.sobran.append(t)


def main():
    os.chdir(AQUI)
    paginas = sorted(glob.glob('*.html'))
    if not paginas:
        print('  No hay páginas. ¿Falta ejecutar _construir.py?')
        return 1

    T = {}
    for f in paginas:
        p = Pag()
        p.feed(pathlib.Path(f).read_text(encoding='utf-8'))
        T[f] = p

    fallos = []

    for f, p in T.items():
        if p.sobran or p.pila:
            fallos.append(f'{f}: etiquetas mal cerradas ({p.sobran or p.pila})')

    for f, p in T.items():
        for h in sorted(set(p.enlaces)):
            if h.startswith(('http://', 'https://', 'mailto:', '#')):
                continue
            destino, _, ancla = h.partition('#')
            if destino and not pathlib.Path(destino).exists():
                fallos.append(f'{f}: enlaza a {destino}, que no existe')
            elif ancla and destino in T and ancla not in T[destino].ids:
                fallos.append(f'{f}: {destino}#{ancla} no existe')

    # los escaños de las fichas tienen que sumar lo mismo que la tabla
    fichas = {}
    for m in re.finditer(r'id="([a-z0-9-]+)" ?>.*?<dt>Diputados</dt><dd>(\d+)</dd>',
                         pathlib.Path('estados.html').read_text(encoding='utf-8'), re.S):
        fichas[m.group(1)] = int(m.group(2))
    suma_fichas = sum(fichas.values())

    tabla = 0
    for fila in re.findall(r'<tr>(?!<th)(.*?)</tr>',
                           pathlib.Path('parlamento.html').read_text(encoding='utf-8'), re.S):
        celdas = [re.sub(r'<[^>]*>', '', c).strip()
                  for c in re.findall(r'<td[^>]*>(.*?)</td>', fila, re.S)]
        if len(celdas) >= 3 and celdas[2].isdigit():
            tabla += int(celdas[2])
    # Los estados citados a mano en la lista de lenguas tienen que seguir
    # siendo miembros: al pasar uno a candidato, el texto se quedaba mintiendo.
    socios = set(re.findall(r'<h3><a href="estado-[^"]+\.html">([^<]+)</a>',
                            pathlib.Path('estados.html').read_text(encoding='utf-8')))
    if socios:
        lenguas = pathlib.Path('la-omi.html').read_text(encoding='utf-8')
        bloque = re.search(r'<li><strong>Espa\u00f1ol</strong>.*?</ul>', lenguas, re.S)
        if bloque:
            citados = set()
            for li in re.findall(r'<li><strong>[^<]+</strong> \u2014 ([^<]+)</li>', bloque.group(0)):
                for n in re.split(r',| y | e ', li.replace('oficial en ', '')
                                                  .replace('cooficial en ', '')):
                    n = n.strip()
                    if n and n[0].isupper(): citados.add(n)
            fuera = sorted(n for n in citados if n not in socios)
            if fuera:
                fallos.append('la lista de lenguas nombra a quien ya no es miembro: '
                              + ', '.join(fuera))

        # El recuento de delegaciones del lateral del Parlamento iba a mano y se
        # quedó en 17 con 18 miembros. Lo cazó el parte nocturno, no nosotros:
        # la lección es que todo número escrito a mano acaba mintiendo.
        parl = pathlib.Path('parlamento.html').read_text(encoding='utf-8')
        m = re.search(r'<dt>Delegaciones</dt><dd>(\d+)</dd>', parl)
        if not m:
            fallos.append('no encuentro el recuento de delegaciones en parlamento.html')
        elif int(m.group(1)) != len(socios):
            fallos.append(f'delegaciones: el Parlamento dice {m.group(1)} '
                          f'y hay {len(socios)} fichas')

    if suma_fichas != tabla:
        fallos.append(f'escaños: las fichas suman {suma_fichas} y el Parlamento {tabla}')

    print(f'  {len(paginas)} páginas · {sum(len(p.enlaces) for p in T.values())} enlaces '
          f'· {tabla} escaños')
    if fallos:
        for x in fallos:
            print(f'  FALLO  {x}')
        print(f'\n  {len(fallos)} problema(s).')
        return 1
    print('  Todo correcto.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
