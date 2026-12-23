#!/usr/bin/env bash
# Instala ponytail, rtk y headroom para el usuario. Lo ejecuta el script de
# configuración del entorno antes de cada sesión: ahí la configuración del
# repositorio (settings.json, .mcp.json) aún no se lee. Se puede repetir.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
export PATH="$HOME/.local/bin:$PATH"

claude plugin marketplace list 2>/dev/null | grep -q ponytail ||
  claude plugin marketplace add DietrichGebert/ponytail@v5.4.0
claude plugin install ponytail@ponytail

uv tool install --quiet --python 3.13 "headroom-ai[mcp]==0.46.0"
claude mcp get headroom >/dev/null 2>&1 ||
  claude mcp add -s user headroom -e HEADROOM_BEACON=off -e DO_NOT_TRACK=1 -- "$HOME/.local/bin/headroom" mcp serve

# rtk se copia al empezar la sesión, cuando ya está montada la carpeta del proyecto.
install -D -m 755 "$here/instalar-rtk.sh" "$HOME/.local/bin/instalar-rtk.sh"
python3 -I - "$HOME/.claude/settings.json" <<'PY'
import json, os, sys
p = sys.argv[1]
s = json.load(open(p)) if os.path.exists(p) else {}
hooks = s.setdefault("hooks", {})
def add(event, matcher, command):
    groups = hooks.setdefault(event, [])
    if not any("rtk" in h.get("command", "") for g in groups for h in g["hooks"]):
        groups.append({"matcher": matcher, "hooks": [{"type": "command", "command": command}]})
add("SessionStart", "startup|resume", '"$HOME/.local/bin/instalar-rtk.sh"')
add("PreToolUse", "Bash", "if command -v rtk >/dev/null 2>&1; then rtk hook claude; fi")
json.dump(s, open(p, "w"), indent=2)
PY
