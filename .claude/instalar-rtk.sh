#!/usr/bin/env bash
# Deja rtk listo al empezar una sesión en la nube. En un ordenador personal no
# hace nada: allí se instala a mano (https://github.com/rtk-ai/rtk#install--forget).
[ "${CLAUDE_CODE_REMOTE:-}" = "true" ] || exit 0
command -v rtk >/dev/null 2>&1 && exit 0

# Copia compilada desde rtk-ai/rtk@a73d9bb (0.49.0, edición Apache-2.0), porque
# estas sesiones no pueden descargar los binarios publicados en GitHub.
copia=/mnt/project-files/herramientas/bin/rtk-linux-x86_64
sha=5c8fa5e1a468ac426df7bc25af91a76f2af16a4d04908cdc9cce0b996084cc79
destino="$HOME/.local/bin/rtk"

mkdir -p "$HOME/.local/bin"
tmp=$(mktemp "$destino.XXXXXX")
if cp "$copia" "$tmp" 2>/dev/null && echo "$sha  $tmp" | sha256sum -c --status; then
  chmod 755 "$tmp" && mv "$tmp" "$destino" && echo "rtk instalado en $destino"
else
  rm -f "$tmp"
  echo "rtk NO está instalado: falta la copia en $copia o no coincide. Avisa a la persona."
fi
exit 0
