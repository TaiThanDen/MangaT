#!/usr/bin/env bash
set -euo pipefail

if [[ ${1:-} == --help ]]; then
    printf 'Usage: bash scripts/install_linux.sh [cpu|cuda13.0|cuda12.6]\n'
    exit 0
fi

fail() { printf 'MangaT: %s\n' "$*" >&2; exit 1; }

[[ $# -le 1 ]] || fail 'See --help for usage.'
[[ $(uname -s) == Linux && $(uname -m) == x86_64 ]] || fail 'This installer targets x86-64 Linux.'
backend=${1:-cpu}
case "$backend" in
    cpu|cuda13.0|cuda12.6) ;;
    *) fail 'Choose cpu, cuda13.0, or cuda12.6.' ;;
esac
command -v uv >/dev/null || fail 'Install uv first: https://docs.astral.sh/uv/getting-started/installation/'

runtime_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../runtime" && pwd)
[[ -f "$runtime_dir/pyproject.toml" && -f "$runtime_dir/uv.lock" ]] || fail 'The MangaT source checkout is incomplete.'
cd -- "$runtime_dir"
UV_PROJECT_ENVIRONMENT=.venv uv sync --locked --python 3.12 --no-default-groups --group "$backend"
.venv/bin/python - "$runtime_dir" "${XDG_DATA_HOME:-$HOME/.local/share}" <<'PY'
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile


def desktop_string(value):
    return value.translate(str.maketrans({"\\": "\\\\", " ": "\\s", "\n": "\\n", "\r": "\\r", "\t": "\\t"}))


runtime = Path(sys.argv[1])
applications = Path(sys.argv[2]) / "applications"
applications.mkdir(parents=True, exist_ok=True)
launcher = applications / "com.mangat.MangaT.desktop"
icon = runtime / "doc/images/icon.png"

entry = (
    "[Desktop Entry]\n"
    "Type=Application\n"
    "Name=MangaT\n"
    "Exec=/usr/bin/env .venv/bin/python -m desktop_qt_ui.main\n"
    f"Path={desktop_string(str(runtime))}\n"
    f"Icon={desktop_string(str(icon))}\n"
    "Terminal=false\n"
    "Categories=Graphics;Viewer;\n"
)
file = NamedTemporaryFile(mode="w", encoding="utf-8", dir=applications, delete=False)
temporary = Path(file.name)
try:
    with file:
        file.write(entry)
    temporary.replace(launcher)
finally:
    temporary.unlink(missing_ok=True)
PY
printf '\nOpen MangaT from your desktop application launcher. For terminal diagnostics:\n  cd %q && .venv/bin/python -m desktop_qt_ui.main\n' "$runtime_dir"
printf '\nFor Google Chrome, register the native host from that directory:\n  .venv/bin/python desktop_qt_ui/mangat_native.py --register-chrome\n'
printf 'Then load this directory at chrome://extensions using Developer mode and Load unpacked:\n  %s/mangat_extension\n' "$runtime_dir"
