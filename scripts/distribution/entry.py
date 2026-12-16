"""Run the installed Qt app or its Chrome native host."""
import json
import os
from pathlib import Path
import runpy
import shutil
import sys
from tempfile import NamedTemporaryFile, mkdtemp

BUNDLE = Path(__file__).resolve().parent
SOURCE = BUNDLE / "runtime"


def linux_runtime():
    # Run with the source app's writable layout while keeping package files read-only.
    base = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    state = base / "mangat" / "desktop-runtime"
    state.mkdir(parents=True, exist_ok=True, mode=0o700)
    # On-demand OCR and inpainting weights belong in the user runtime.
    (state / "models").mkdir(mode=0o700, exist_ok=True)
    for item in SOURCE.iterdir():
        if item.name == "models":
            continue
        target = state / item.name
        if item.name in {"config", "dict", "presets"}:
            for source_file in item.rglob("*"):
                if source_file.is_file():
                    user_file = target / source_file.relative_to(item)
                    user_file.parent.mkdir(parents=True, exist_ok=True)
                    try:
                        with user_file.open("xb") as handle, source_file.open("rb") as source:
                            shutil.copyfileobj(source, handle)
                    except FileExistsError:
                        pass
        else:
            try:
                target.symlink_to(item, target_is_directory=item.is_dir())
            except FileExistsError:
                if not target.is_symlink() or target.readlink() != item:
                    raise RuntimeError(f"Unexpected file in MangaT's runtime directory: {target}")
    return state



def _copy_private(source, target):
    target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=target.parent, delete=False) as output:
        temp = Path(output.name)
        try:
            with source.open("rb") as handle:
                shutil.copyfileobj(handle, output)
            output.flush()
            temp.replace(target)
        finally:
            temp.unlink(missing_ok=True)


def import_settings(previous, state):
    """Copy local preferences and API profiles after the user selects a source checkout."""
    from desktop_qt_ui.mangat_store import acquire_instance_lock

    previous = previous.expanduser().resolve()
    state = state.resolve()
    if previous == state:
        raise ValueError("Choose the previous MangaT runtime directory.")

    user_config = previous / "config" / "config.json"
    if (not user_config.is_file() or user_config.resolve() != user_config
            or not isinstance(json.loads(user_config.read_text(encoding="utf-8")), dict)):
        raise ValueError("The selected directory must contain a MangaT config/config.json.")

    files = [Path("config/config.json")]
    env = previous / ".env"
    if env.is_file() and not env.is_symlink():
        files.append(Path(".env"))
    for name in ("config", "dict", "presets"):
        folder = previous / name
        if folder.is_symlink():
            continue
        files.extend(
            file.relative_to(previous) for file in sorted(folder.rglob("*"))
            if file.is_file() and not file.is_symlink() and file != user_config
            and file.name != "config-example.json"
        )

    lock = acquire_instance_lock()
    if lock is None:
        raise OSError("Close MangaT before importing settings.")
    with lock:
        for item in files:
            target = state / item
            if target.resolve() != target or (target.exists() and not target.is_file()):
                raise ValueError(f"Unexpected settings path: {item}")
        backup = Path(mkdtemp(prefix="settings-backup-", dir=state.parent))
        copies = []
        for item in files:
            if (state / item).exists():
                _copy_private(state / item, backup / item)
        try:
            for item in files:
                _copy_private(previous / item, state / item)
                copies.append(item)
        except OSError:
            for item in reversed(copies):
                saved = backup / item
                if saved.exists():
                    _copy_private(saved, state / item)
                else:
                    (state / item).unlink()
            raise
    return backup


def main():
    os.environ["MANGAT_INSTALLED_ENTRY"] = str(Path(__file__).resolve())
    if sys.argv[1:2] == ["--native"]:
        del sys.argv[1]
        sys.path.insert(0, str(SOURCE / "desktop_qt_ui"))
        runpy.run_path(str(SOURCE / "desktop_qt_ui/mangat_native.py"), run_name="__main__")
    else:
        runtime = SOURCE if sys.platform == "win32" else linux_runtime()
        sys.path.insert(0, str(runtime))
        if sys.platform == "linux" and sys.argv[1:2] == ["--import-settings"]:
            if len(sys.argv) != 3:
                raise SystemExit("Usage: mangat --import-settings /path/to/previous/runtime")
            try:
                backup = import_settings(Path(sys.argv[2]), runtime)
            except (OSError, ValueError) as error:
                raise SystemExit(f"Settings import failed: {error}") from None
            print(f"Settings imported. Previous installed settings were backed up to {backup}")
            return
        os.chdir(runtime)
        module = {"--reader-ai": "desktop_qt_ui.mangat_reader_ai", "--missed-dialogue": "desktop_qt_ui.mangat_missed_dialogue"}.get(sys.argv[1] if len(sys.argv) > 1 else "", "desktop_qt_ui.main")
        runpy.run_module(module, run_name="__main__")


if __name__ == "__main__":
    main()
