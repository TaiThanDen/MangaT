"""Run the installed Qt app or its Chrome native host."""
import os
from pathlib import Path
import runpy
import shutil
import sys

BUNDLE = Path(__file__).resolve().parent
SOURCE = BUNDLE / "runtime"


def linux_runtime():
    # Run with the source app's writable layout while keeping package files read-only.
    base = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    state = base / "mangat" / "desktop-runtime"
    state.mkdir(parents=True, exist_ok=True, mode=0o700)
    for item in SOURCE.iterdir():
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


def main():
    os.environ["MANGAT_INSTALLED_ENTRY"] = str(Path(__file__).resolve())
    if sys.argv[1:2] == ["--native"]:
        del sys.argv[1]
        sys.path.insert(0, str(SOURCE / "desktop_qt_ui"))
        runpy.run_path(str(SOURCE / "desktop_qt_ui/mangat_native.py"), run_name="__main__")
    else:
        runtime = SOURCE if sys.platform == "win32" else linux_runtime()
        os.chdir(runtime)
        sys.path.insert(0, str(runtime))
        module = "desktop_qt_ui.mangat_reader_ai" if sys.argv[1:2] == ["--reader-ai"] else "desktop_qt_ui.main"
        runpy.run_module(module, run_name="__main__")


if __name__ == "__main__":
    main()
