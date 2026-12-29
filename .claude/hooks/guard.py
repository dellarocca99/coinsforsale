"""Guardas de los subagentes (hooks PreToolUse definidos en .claude/agents/*.md).

Modos:
  side-effects     bloquea comandos con efectos externos (git commit/push/reset/checkout de archivos,
                   ml_sync --apply, borrar archivos fuera del scratchpad). Para abm, reviewer, tester, ideas.
  paths <prefijo>  solo permite Write/Edit dentro de <prefijo> (relativo a la raíz del repo).

Lee el JSON del hook por stdin. Bloquea saliendo con código 2 y el motivo en stderr.
"""
import json
import os
import re
import sys

SIDE_EFFECTS = [
    (r"\bgit\s+(commit|push|merge|rebase|reset|revert|tag|stash)\b", "git que cambia el historial o publica"),
    (r"\bgit\s+(checkout|restore)\b.*\s--\s", "git checkout/restore de archivos (descarta cambios)"),
    (r"\bgit\s+clean\b", "git clean"),
    (r"ml_sync\.py\b.*--apply", "ml_sync --apply (cambia MercadoLibre y hace commit+push)"),
    (r"\bgh\s+(pr|release|repo)\s+(create|merge|edit|delete)", "gh con efectos externos"),
]


def block(msg):
    print(f"Bloqueado por la guarda de este subagente: {msg}. "
          "Eso lo hace el ejecutor después del OK del usuario: devolvé tu reporte al orquestador.",
          file=sys.stderr)
    sys.exit(2)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "side-effects"
    try:
        data = json.load(sys.stdin)
    except Exception:
        sys.exit(0)
    tool_input = data.get("tool_input") or {}

    if mode == "side-effects":
        cmd = tool_input.get("command") or ""
        for pattern, why in SIDE_EFFECTS:
            if re.search(pattern, cmd, re.IGNORECASE):
                block(why)
    elif mode == "paths":
        prefix = os.path.normcase(os.path.normpath(sys.argv[2]))
        root = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()
        path = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
        rel = os.path.normcase(os.path.relpath(os.path.abspath(os.path.join(root, path)), root))
        if not (rel == prefix or rel.startswith(prefix + os.sep)):
            block(f"este subagente solo puede escribir en {sys.argv[2]} (intentó {path})")
    sys.exit(0)


if __name__ == "__main__":
    main()
