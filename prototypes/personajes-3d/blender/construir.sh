#!/usr/bin/env bash
# Rehace los modelos desde cero (o solo los que se pidan: construir.sh juana). Necesita Python 3.13, Node y unos 3 GB libres; tarda unos tres minutos por personaje.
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
mkdir -p ../modelos
construir() {
  export PERSONAJE="$1" PYTHONDONTWRITEBYTECODE=1; local obra="$TALLER/w/$1"; mkdir -p "$obra"
  for paso in cuerpo "armadura_$1" hornear animar; do echo "== $1: $paso"; "$TALLER/v/bin/python" "$paso.py" > "$obra/$paso.log" 2>&1 || { tail -n 20 "$obra/$paso.log"; exit 1; }; done
  # se ve a distancia de batalla: con un cuarto de los triángulos y texturas de 1024 basta
  npx --yes @gltf-transform/cli@4.5.1 optimize "$obra/crudo.glb" "../modelos/$1.glb" --compress meshopt \
    --simplify true --simplify-ratio 0.2 --simplify-error 0.002 \
    --flatten false --join false --instance false --palette false --texture-compress webp --texture-size 1024
}
[ $# -gt 0 ] || set -- aquiles juana cleopatra thor merlin samurai jaguar medusa gengis anubis zeus cesar arturo valquiria barbanegra wukong \
  atenea hercules isis leonidas hefesto adriano legionario ramses momia cid templario jinete odin loki ragnar escudera amaterasu \
  tomoe musashi ninja viriato isabel capitan quijote lezo tercio cuauhtemoc moctezuma quetzalcoatl inmortal guanyu mulan terracota gilgamesh boudica druida morrigan bonny
for p; do construir "$p"; done
