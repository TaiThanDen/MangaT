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
printf '\nStart MangaT:\n  cd %q && .venv/bin/python -m desktop_qt_ui.main\n' "$runtime_dir"
printf '\nRegister the Chrome native host from that directory:\n  .venv/bin/python desktop_qt_ui/mangat_native.py --register-chrome\n'
printf 'In chrome://extensions, enable Developer mode and load this unpacked extension:\n  %s/mangat_extension\n' "$runtime_dir"
