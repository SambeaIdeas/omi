#!/bin/sh
# Reúne en dist/ lo único que se publica.
#
# Lo usan igual GitHub Pages y Netlify: si cada uno copiara sus cosas por su
# cuenta, acabarían sirviendo sitios distintos sin que nadie se diera cuenta.
#
# Fuera del dist quedan los guiones (_construir.py y compañía), las propuestas
# antiguas y js/_defs.html, que son material de trabajo y no del portal.
set -eu

rm -rf dist
mkdir -p dist/assets dist/js

cp ./*.html dist/
cp -r css dist/
cp js/*.js dist/js/                 # hace falta desde que existe OMI-Cuentas
cp -r assets/banderas dist/assets/
cp assets/emblema.svg dist/assets/  # las demás imágenes de assets/ no se usan
cp datos/delegaciones.json dist/
cp datos/voz.json dist/           # respaldo de js/voz.js si Firestore no contesta
touch dist/.nojekyll

echo "dist: $(find dist -type f | wc -l) archivos"
