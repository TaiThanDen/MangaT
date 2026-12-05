#!/usr/bin/env bash
set -euo pipefail

runtime_url=https://github.com/TaiThanDen/manga-translator-ui.git
runtime_revision=c6cfc549c20e3095857de03944cc1bde82572fb7

if [[ ${1:-} == --help ]]; then
    printf 'Usage: bash scripts/install_linux.sh [runtime-directory] [cpu|cuda13.0|cuda12.6]\n'
    exit 0
fi

fail() { printf 'MangaT: %s\n' "$*" >&2; exit 1; }

[[ $# -le 2 ]] || fail 'See --help for usage.'
[[ $(uname -s) == Linux && $(uname -m) == x86_64 ]] || fail 'This installer targets x86-64 Linux.'
backend=${2:-cpu}
case "$backend" in
    cpu|cuda13.0|cuda12.6) ;;
    *) fail 'Choose cpu, cuda13.0, or cuda12.6.' ;;
esac
command -v git >/dev/null || fail 'Install Git first.'
command -v uv >/dev/null || fail 'Install uv first: https://docs.astral.sh/uv/getting-started/installation/'

runtime_dir=$(realpath -m -- "${1:-${XDG_DATA_HOME:-$HOME/.local/share}/mangat-runtime}")
if [[ ! -e "$runtime_dir" ]]; then
    parent=$(dirname -- "$runtime_dir")
    mkdir -p -- "$parent"
    staging=$(mktemp -d -- "$parent/.mangat-install.XXXXXX")
    trap 'rm -rf -- "$staging"' EXIT
    git -C "$staging" init -q
    git -C "$staging" remote add origin "$runtime_url"
    git -C "$staging" fetch --depth=1 origin "$runtime_revision"
    git -C "$staging" switch --detach "$runtime_revision"
    mv -T -n -- "$staging" "$runtime_dir"
    [[ ! -e "$staging" ]] || fail "Destination appeared during installation: $runtime_dir"
    trap - EXIT
fi

checkout_root=$(git -C "$runtime_dir" rev-parse --show-toplevel 2>/dev/null) || fail 'The destination already exists. Choose a new directory.'
[[ "$checkout_root" == "$runtime_dir" && $(git -C "$runtime_dir" rev-parse HEAD) == "$runtime_revision" ]] || fail 'The destination contains a different checkout. Choose a new directory.'
[[ -z $(git -C "$runtime_dir" status --porcelain --untracked-files=no) ]] || fail 'The runtime checkout has tracked changes. Choose a new directory.'

cd -- "$runtime_dir"
UV_PROJECT_ENVIRONMENT=.venv uv sync --locked --python 3.12 --no-default-groups --group "$backend"
printf '\nStart the app:\n  cd %q && .venv/bin/python -m desktop_qt_ui.main\n' "$runtime_dir"
printf '\nFor Google Chrome, register the native host from that directory:\n  .venv/bin/python desktop_qt_ui/mangat_native.py --register-chrome\n'
printf 'Then load this directory at chrome://extensions using Developer mode and Load unpacked:\n  %s/mangat_extension\n' "$runtime_dir"
