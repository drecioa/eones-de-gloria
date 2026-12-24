#!/usr/bin/env bash
# Rehace modelos/aquiles.glb desde cero. Necesita Python 3.13, Node y unos 3 GB libres; tarda unos minutos.
set -euo pipefail
export TALLER="${TALLER:-/tmp/taller-aquiles}"
aqui="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$TALLER/w" "$TALLER/mpfb" "$TALLER/assets/deb"
[ -d "$TALLER/v" ] || { python3 -m venv "$TALLER/v"; "$TALLER/v/bin/pip" install -q bpy==5.3.1; }
# shortcut: MPFB se baja de su rama master, fijar un commit si un cambio suyo rompe la construcción
[ -n "$(ls "$TALLER/mpfb")" ] || curl -fsSL https://codeload.github.com/makehumancommunity/mpfb2/tar.gz/refs/heads/master | tar xz -C "$TALLER/mpfb"
if [ ! -d "$TALLER/assets/deb/usr" ]; then
  curl -fsSL -o "$TALLER/mh.deb" http://archive.ubuntu.com/ubuntu/pool/universe/m/makehuman/makehuman-data_1.1.1-1_all.deb
  dpkg-deb -x "$TALLER/mh.deb" "$TALLER/assets/deb" && rm "$TALLER/mh.deb"
  # la línea «tag» entre los vértices confunde al lector de MPFB
  sed -i '/^tag /d' "$TALLER"/assets/deb/usr/share/makehuman/data/{eyebrows,eyelashes,hair,eyes}/*/*.mhclo
  "$TALLER/v/bin/python" "$aqui/mallas.py"
fi
cd "$aqui"
for paso in cuerpo armadura hornear animar; do echo "== $paso"; PYTHONDONTWRITEBYTECODE=1 "$TALLER/v/bin/python" "$paso.py" > "$TALLER/w/$paso.log" 2>&1 || { tail -20 "$TALLER/w/$paso.log"; exit 1; }; done
mkdir -p ../modelos
# se ve a distancia de batalla: con un cuarto de los triángulos y texturas de 1024 basta
npx --yes @gltf-transform/cli@4.5.1 optimize "$TALLER/w/aquiles_crudo.glb" ../modelos/aquiles.glb --compress meshopt \
  --simplify true --simplify-ratio 0.22 --simplify-error 0.004 \
  --flatten false --join false --instance false --palette false --texture-compress webp --texture-size 1024
