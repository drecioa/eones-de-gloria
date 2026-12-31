#!/usr/bin/env bash
# Rehace los modelos desde cero (o solo los que se pidan: construir.sh juana galicia). Necesita Python 3.13, Node y unos 3 GB libres; tarda unos tres minutos por personaje y uno por barco.
set -euo pipefail
export TALLER="${TALLER:-/tmp/taller-aquiles}"
aqui="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$TALLER/w" "$TALLER/mpfb" "$TALLER/assets/deb"
[ -d "$TALLER/v" ] || { python3 -m venv "$TALLER/v"; "$TALLER/v/bin/pip" install -q bpy==5.3.1; }
"$TALLER/v/bin/pip" install -q pillow==13.0.0 # pinta las velas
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
mkdir -p ../../public/modelos
BARCOS=" galicia juncorojo trirreme venganza goldenhind clewbay drakkar naglfar argo dromon barcasolar shtandart "
botar() {
  export PYTHONDONTWRITEBYTECODE=1; local obra="$TALLER/w/$1"; mkdir -p "$obra"; echo "== $1: barco"
  BARCO="$1" "$TALLER/v/bin/python" barcos.py > "$obra/barco.log" 2>&1 || { tail -n 20 "$obra/barco.log"; exit 1; }
  # sin --prune-attributes se perdería el atributo que mueve las velas
  npx --yes @gltf-transform/cli@4.5.1 optimize "$obra/crudo.glb" "../../public/modelos/$1.glb" --compress meshopt \
    --simplify true --simplify-ratio 0.4 --simplify-error 0.001 --prune-attributes false \
    --flatten false --join false --instance false --palette false --texture-compress webp --texture-size 1024
}
# se ve a distancia de batalla: con un cuarto de los triángulos y texturas de 1024 basta
aligerar() {
  local parte=0.2 error=0.002; case "$1" in medusa|artemisia) parte=0.3 error=0.0008;; capitan) error=0.0014;; bismarck) error=0.0012;; rocinante|sleipnir|molino|druida|globo|nube|simurgh|zmey|planeador|b17|zepelin|gondola|bombas|motor) parte=0.3 error=0.0008;; agustina) parte=0.3 error=0.0007;; hercules|ishtar) parte=0.25 error=0.0012;; federico) parte=0.15 error=0.003;; cabras) parte=0.12 error=0.0015;; esac  # las serpientes, el grifo y las trenzas son finos y con menos detalle salen angulosos, como los bordados del Gran Capitán, el laurel de Bismarck, las riendas de Rocinante y Sleipnir, las aspas del molino, la red del globo y la corona de muérdago; el pañuelo de Agustina y los rizos de Hércules se romperían
  npx --yes @gltf-transform/cli@4.5.1 optimize "$TALLER/w/$1/crudo.glb" "../../public/modelos/$1.glb" --compress meshopt \
    --simplify true --simplify-ratio "$parte" --simplify-error "$error" \
    --flatten false --join false --instance false --palette false --texture-compress webp --texture-size "${2:-1024}"
}
construir() {
  export PERSONAJE="$1" PYTHONDONTWRITEBYTECODE=1; local obra="$TALLER/w/$1"; mkdir -p "$obra"
  for paso in cuerpo "armadura_$1" hornear animar; do echo "== $1: $paso"; "$TALLER/v/bin/python" "$paso.py" > "$obra/$paso.log" 2>&1 || { tail -n 20 "$obra/$paso.log"; exit 1; }; done
  case "$1" in espartano|arcabucero|granadero) aligerar "$1" 512;; *) aligerar "$1";; esac # los que solo salen un par de segundos, de escolta
}
# El decorado de un campo de batalla (construir.sh campo-desierto): tarda unos cuatro minutos y no entra en la tanda sin nombres.
campo() {
  export PERSONAJE="$1" PYTHONDONTWRITEBYTECODE=1; local obra="$TALLER/w/$1"; mkdir -p "$obra"; echo "== $1: campo"
  "$TALLER/v/bin/python" campo.py > "$obra/campo.log" 2>&1 || { tail -n 20 "$obra/campo.log"; exit 1; }
  npx --yes @gltf-transform/cli@4.5.1 optimize "$obra/crudo.glb" "../../public/modelos/$1.glb" --compress meshopt \
    --simplify false --flatten false --join false --instance false --palette false --texture-compress webp --texture-size 2048
}
# Lo que no lleva cuerpo de persona: el carro de Ramsés con sus dos caballos , el de Thor con sus dos machos cabríos, Rocinante y Sleipnir (galope), el Simurgh (aleteo), el Sherman de Patton (orugas), la lancha de Eisenhower (rampa) y el cañón de Agustina, la batería del Káiser, el molino de Don Quijote, el triplano del Barón Rojo, el B-17 de Eisenhower, el globo de Lincoln, la nube de Wukong, el planeador de Ibn Firnás, el ramo de la Druida y el tratado de Bismarck (exportar).
rodar() {
  export PERSONAJE="$1" PYTHONDONTWRITEBYTECODE=1; local obra="$TALLER/w/$1"; mkdir -p "$obra"
  for paso in "$1" hornear "$2"; do echo "== $1: $paso"; "$TALLER/v/bin/python" "$paso.py" > "$obra/$paso.log" 2>&1 || { tail -n 20 "$obra/$paso.log"; exit 1; }; done
  aligerar "$1"
}
# El áspid de Cleopatra y la víbora de Medusa: ya llevan su textura y los triángulos justos.
sierpe() {
  export PERSONAJE="$1" PYTHONDONTWRITEBYTECODE=1; local obra="$TALLER/w/$1"; mkdir -p "$obra"; echo "== $1: serpiente"
  "$TALLER/v/bin/python" serpientes.py > "$obra/serpiente.log" 2>&1 || { tail -n 20 "$obra/serpiente.log"; exit 1; }
  npx --yes @gltf-transform/cli@4.5.1 optimize "$obra/crudo.glb" "../../public/modelos/$1.glb" --compress meshopt \
    --simplify false --flatten false --join false --instance false --palette false --texture-compress webp --texture-size 1024
}
[ $# -gt 0 ] || set -- $(ls armadura_*.py | sed 's/armadura_//; s/\.py//') carro cabras rocinante sleipnir simurgh zmey tanque lancha canon bateria molino triplano b17 zepelin gondola bombas motor globo nube planeador muerdago tratado aspid vibora $BARCOS
for p; do if [[ "$p" == campo-* ]]; then campo "$p"; elif [[ "$p" == @(carro|cabras|rocinante|sleipnir) ]]; then rodar "$p" galope; elif [[ "$p" == @(simurgh|zmey) ]]; then rodar "$p" aleteo; elif [ "$p" = tanque ]; then rodar tanque orugas; elif [ "$p" = lancha ]; then rodar lancha rampa; elif [[ "$p" == @(canon|bateria|molino|triplano|b17|zepelin|gondola|bombas|motor|globo|nube|planeador|muerdago|tratado) ]]; then rodar "$p" exportar; elif [[ "$p" == @(aspid|vibora) ]]; then sierpe "$p"; elif [[ "$BARCOS" == *" $p "* ]]; then botar "$p"; else construir "$p"; fi; done
