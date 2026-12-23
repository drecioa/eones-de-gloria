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
install -D -m 755 "$here/comprimir" "$HOME/.local/bin/comprimir"

# rtk se copia al empezar la sesión, cuando ya está montada la carpeta del proyecto.
install -D -m 755 "$here/instalar-rtk.sh" "$HOME/.local/bin/instalar-rtk.sh"
python3 -I - "$HOME/.claude/settings.json" <<'PY'
import json, os, sys
p = sys.argv[1]
s = json.load(open(p)) if os.path.exists(p) else {}
hooks = s.setdefault("hooks", {})
def rtk(group):
    return any("rtk" in h.get("command", "") for h in group["hooks"])
# Sin hook PreToolUse: en la nube no se permite que un hook reescriba comandos y los bloquea.
hooks["PreToolUse"] = [g for g in hooks.get("PreToolUse", []) if not rtk(g)]
if not any(rtk(g) for g in hooks.setdefault("SessionStart", [])):
    hooks["SessionStart"].append({"matcher": "startup|resume", "hooks": [
        {"type": "command", "command": '"$HOME/.local/bin/instalar-rtk.sh"'}]})
json.dump(s, open(p, "w"), indent=2)
PY
