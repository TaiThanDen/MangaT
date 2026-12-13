"""Exercise the installed native host and the bundled Qt runtime."""
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

HOST = "com.mangat.library"
WINDOW_CHECK = """
import os
from pathlib import Path
import runpy
import sys
import torch
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication

original_exec = QApplication.exec

def verify_window():
    from services.update_service import ReleaseInstaller, UpdateInfo, installed_update_command
    from ui.main_page.pages.about_page import UpdateDialog

    app = QApplication.instance()
    windows = [widget for widget in app.topLevelWidgets() if widget.isVisible() and hasattr(widget, "main_view")]
    ok = installed_update_command() and app.applicationDisplayName() == "MangaT" and not app.windowIcon().isNull() and any(
        widget.windowTitle().startswith("MangaT v")
        and widget.main_view.about_app_name.text() == "MangaT"
        and widget.main_view.about_app_description.text().startswith("MangaT ")
        for widget in windows
    )
    if ok:
        window = windows[0]
        installer = ReleaseInstaller("fixture", "https://github.com/fixture", 1, "0" * 64)
        info = UpdateInfo("3.0.13", "3.0.14", "https://github.com/fixture", "", installer)
        dialog = UpdateDialog(info, lambda key, **values: key.format(**values), window)
        ok = dialog.yesButton.text() == "Update Now"
        dialog.deleteLater()
    if ok and sys.platform == "linux":
        from manga_translator.utils.inference import ModelWrapper

        model_cache = Path(ModelWrapper._MODEL_DIR)
        expected = Path(os.environ["XDG_DATA_HOME"]) / "mangat/desktop-runtime/models"
        ok = model_cache == expected
        if ok:
            try:
                model_cache.mkdir(exist_ok=True)
                (model_cache / "write-check").write_bytes(b"cache")
            except OSError as error:
                print(f"Model cache is not writable: {error}", file=sys.stderr)
                ok = False
    app.exit(0 if ok else 1)

def checked_exec():
    QTimer.singleShot(500, verify_window)
    return original_exec()

QApplication.exec = staticmethod(checked_exec)
entry = sys.argv[1]
sys.argv = [entry]
runpy.run_path(entry, run_name="__main__")
"""


def installed_paths():
    if sys.platform == "win32":
        import winreg

        key = r"Software\Google\Chrome\NativeMessagingHosts" + "\\" + HOST
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key) as handle:
            manifest_file = Path(winreg.QueryValueEx(handle, "")[0])
        bundle = manifest_file.parent
        return bundle, bundle / "python/python.exe", manifest_file
    bundle = Path("/usr/lib/mangat")
    return bundle, bundle / "python/bin/python3.12", Path(f"/etc/opt/chrome/native-messaging-hosts/{HOST}.json")


def check():
    bundle, python, manifest_file = installed_paths()
    manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    host = manifest_file.parent / manifest["path"]
    request = json.dumps({"kind": "status"}).encode()
    frame = struct.pack("=I", len(request)) + request
    with TemporaryDirectory(prefix="MangaT thử ") as temp:
        work = Path(temp)
        env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software",
                   MANGAT_LIBRARY_DIR=str(work / "library"), XDG_DATA_HOME=str(work / "data"),
                   XDG_CONFIG_HOME=str(work / "config"), MANGAT_LIBRARY_SETTINGS_DIR=str(work / "settings"),
                   YOLO_CONFIG_DIR=str(work / "yolo"), MPLCONFIGDIR=str(work / "matplotlib"))
        reply = subprocess.run([str(host), manifest["allowed_origins"][0]], input=frame,
                               capture_output=True, check=True, timeout=30, env=env).stdout
        size, = struct.unpack("=I", reply[:4])
        assert size == len(reply[4:]) and json.loads(reply[4:])["ok"], reply
        assert (work / "library/library.sqlite3").is_file()
        subprocess.run([str(python), "-I", "-B", "-c", WINDOW_CHECK, str(bundle / "mangat_entry.py")],
                       check=True, timeout=120, env=env)
        print("Installed native host, Qt window, Update Now button and applicable model cache checks passed.")


if __name__ == "__main__":
    check()
